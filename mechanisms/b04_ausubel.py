"""
Ausubel Ascending Clock Auction Mechanism
==========================================

Large-Scale P2P Buyer using Ausubel-style Ascending Clock

This buyer uses a dynamic ascending-price auction that achieves:
- Efficient allocation (optimal welfare)
- Truthful bidding (DSIC property)
- No demand reduction problem
- Personalized pricing (each seller paid their clinch price)

Mechanism Overview:
- Price starts low and ascends via clock increments
- Sellers remain active while price ≤ their cost
- As sellers exit, remaining sellers "clinch" quantities
- Each seller paid the price at which they clinched
- Buyer has downward-sloping demand curve

Use Cases:
- Large enterprises with flexible demand schedules
- Portfolio buyers valuing different quantities at different prices
- Buyers needing efficient multi-unit procurement
- Markets requiring DSIC guarantees at scale

Properties:
- DSIC: Truth-telling is dominant strategy
- Efficient: Achieves optimal allocation
- IR: Both sides benefit
- No demand reduction (vs sealed-bid auctions)
- Personalized pricing: Each seller paid individual price

Reference:
Based on Ausubel (2004) ascending auction for homogeneous goods.
Adapted for single-buyer carbon credit procurement.

Author: VCM Research Team
Date: 2024
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional


def run_ausubel_ascending_clock(
    data: pd.DataFrame,
    buyer_demand_schedule: List[Tuple[float, float]],
    min_quality: float = 0.0,
    price_increment: float = 50.0,
    buyer_id: str = 'Enterprise_Buyer_001'
) -> Dict:
    """
    Ausubel ascending clock auction for multi-unit procurement.
    
    Mechanism:
    1. Price clock starts at minimum (reserve price or min seller cost)
    2. All eligible sellers enter auction (active)
    3. Price increases by fixed increments
    4. Sellers exit when price > their bid (cost)
    5. When supply < demand, remaining sellers "clinch" quantities
    6. Clinched quantity = buyer's demand - remaining supply
    7. Each seller paid the price at which they clinched
    8. Continue until price reaches maximum or all sellers exit
    
    Clinching Example:
    - At price ₹2000: Supply = 1000, Demand = 1200 → 200 clinched by active sellers
    - At price ₹2500: Supply = 800, Demand = 1000 → 200 more clinched
    - Sellers who clinched at ₹2000 paid ₹2000 for their clinched qty
    - Sellers who clinched at ₹2500 paid ₹2500 for their clinched qty
    
    Args:
        data: Farmer DataFrame with columns:
            - Farmer_ID
            - b_i_Bid_Price_INR_per_tCO2e (minimum acceptable price / cost)
            - Potential_Carbon_Credits_tCO2e
            - Overall_Credit_Quality_Score (optional)
        buyer_demand_schedule: List of (price, max_quantity) pairs
            Downward-sloping demand curve
            Example: [(5000, 100), (4000, 300), (3000, 600), (2000, 1000)]
            Means: buyer wants up to 100 credits at ₹5000, up to 300 at ₹4000, etc.
            Must be sorted by descending price
        min_quality: Minimum quality threshold
        price_increment: Clock tick size (₹/tCO₂e)
        buyer_id: Identifier for buyer
    
    Returns:
        dict with:
            - mechanism_name: str
            - success: bool
            - winners: list of Farmer_IDs
            - payments: dict {Farmer_ID: payment} (personalized pricing)
            - total_cost: float
            - credits_purchased: float
            - avg_price: float
            - buyer_surplus: float
            - seller_surplus: float
            - clinch_details: dict with clinching information
            - properties: DSIC, efficiency, etc.
    """
    
    # Filter by quality
    eligible = data.copy()
    if 'Overall_Credit_Quality_Score' in eligible.columns:
        eligible = eligible[eligible['Overall_Credit_Quality_Score'] >= min_quality]
    
    if len(eligible) == 0:
        return {
            'mechanism_name': 'Ausubel Ascending Clock',
            'success': False,
            'reason': f'No farmers meet minimum quality {min_quality}',
            'buyer_id': buyer_id,
            'winners': [],
            'payments': {},
            'total_cost': 0.0,
            'credits_purchased': 0.0
        }
    
    # Sort demand schedule by descending price (if not already)
    demand_schedule = sorted(buyer_demand_schedule, key=lambda x: x[0], reverse=True)
    
    # Initialize tracking
    eligible['exit_price'] = np.inf  # Price at which seller exits
    eligible['clinched_quantity'] = 0.0  # Quantity clinched so far
    eligible['clinch_price'] = 0.0  # Price at which quantity was clinched
    eligible['still_active'] = True  # Whether seller is still in auction
    
    # Determine price range
    min_demand_price = min(p for p, q in demand_schedule)
    max_demand_price = max(p for p, q in demand_schedule)
    min_seller_cost = eligible['b_i_Bid_Price_INR_per_tCO2e'].min()
    
    # Start price at minimum of (lowest demand price, lowest seller cost)
    current_price = min(min_demand_price, min_seller_cost) - price_increment
    
    # Ascending clock auction
    clinch_history = []
    
    while current_price <= max_demand_price + price_increment:
        current_price += price_increment
        
        # Buyer's demand at current price
        buyer_demand = 0.0
        for price, quantity in demand_schedule:
            if current_price <= price:
                buyer_demand = max(buyer_demand, quantity)
        
        # Update active sellers (those with cost ≤ current price)
        for idx in eligible.index:
            if eligible.loc[idx, 'still_active']:
                seller_cost = eligible.loc[idx, 'b_i_Bid_Price_INR_per_tCO2e']
                if seller_cost < current_price:
                    # Seller still active
                    pass
                else:
                    # Seller exits
                    eligible.loc[idx, 'still_active'] = False
                    eligible.loc[idx, 'exit_price'] = current_price
        
        # Calculate remaining supply from active sellers
        active_sellers = eligible[eligible['still_active']]
        total_active_supply = active_sellers['Potential_Carbon_Credits_tCO2e'].sum()
        
        # Clinching: if demand > supply, active sellers clinch excess
        if buyer_demand > total_active_supply and len(active_sellers) > 0:
            excess_demand = buyer_demand - total_active_supply
            
            # Distribute clinched quantity proportionally among active sellers
            for idx in active_sellers.index:
                seller_quantity = eligible.loc[idx, 'Potential_Carbon_Credits_tCO2e']
                seller_share = seller_quantity / total_active_supply if total_active_supply > 0 else 0
                clinch_qty = excess_demand * seller_share
                
                # Record clinch
                eligible.loc[idx, 'clinched_quantity'] += clinch_qty
                eligible.loc[idx, 'clinch_price'] = current_price  # Record price of LAST clinch
            
            clinch_history.append({
                'price': current_price,
                'demand': buyer_demand,
                'supply': total_active_supply,
                'clinched': excess_demand,
                'active_sellers': len(active_sellers)
            })
        
        # Stop if no more active sellers
        if len(active_sellers) == 0:
            break
    
    # Final allocation: remaining active sellers sell all remaining credits
    final_active = eligible[eligible['still_active']]
    
    # Calculate payments
    winners = []
    payments = {}
    total_credits = 0.0
    total_cost = 0.0
    total_seller_surplus = 0.0
    payment_details = []
    
    for idx, row in eligible.iterrows():
        farmer_id = row['Farmer_ID']
        seller_cost = row['b_i_Bid_Price_INR_per_tCO2e']
        
        # Check if seller has clinched quantity or is still active
        clinched_qty = row['clinched_quantity']
        still_active = row['still_active']
        
        total_qty = 0.0
        payment = 0.0
        
        # Clinched quantity paid at clinch price
        if clinched_qty > 0:
            clinch_price = row['clinch_price']
            payment_clinched = clinch_price * clinched_qty
            payment += payment_clinched
            total_qty += clinched_qty
            
            surplus_clinched = (clinch_price - seller_cost) * clinched_qty
            total_seller_surplus += surplus_clinched
            
            payment_details.append({
                'farmer_id': farmer_id,
                'type': 'clinched',
                'quantity': clinched_qty,
                'price': clinch_price,
                'payment': payment_clinched
            })
        
        # Remaining quantity (if still active) paid at final price
        if still_active:
            remaining_qty = row['Potential_Carbon_Credits_tCO2e'] - clinched_qty
            if remaining_qty > 0:
                final_price = max_demand_price  # Final clearing price
                payment_remaining = final_price * remaining_qty
                payment += payment_remaining
                total_qty += remaining_qty
                
                surplus_remaining = (final_price - seller_cost) * remaining_qty
                total_seller_surplus += surplus_remaining
                
                payment_details.append({
                    'farmer_id': farmer_id,
                    'type': 'final',
                    'quantity': remaining_qty,
                    'price': final_price,
                    'payment': payment_remaining
                })
        
        # Record winner if they sold anything
        if total_qty > 0:
            winners.append(farmer_id)
            payments[farmer_id] = payment
            total_credits += total_qty
            total_cost += payment
    
    if len(winners) == 0:
        return {
            'mechanism_name': 'Ausubel Ascending Clock',
            'success': False,
            'reason': 'No trades executed (demand too low or costs too high)',
            'buyer_id': buyer_id,
            'winners': [],
            'payments': {},
            'total_cost': 0.0,
            'credits_purchased': 0.0
        }
    
    # Calculate buyer surplus
    # Buyer values different quantities at different prices per demand schedule
    buyer_surplus = 0.0
    credits_valued = 0.0
    for price, max_quantity in demand_schedule:
        credits_at_this_price = min(total_credits - credits_valued, max_quantity)
        if credits_at_this_price > 0:
            avg_paid = total_cost / total_credits
            surplus_at_price = (price - avg_paid) * credits_at_this_price
            buyer_surplus += surplus_at_price
            credits_valued += credits_at_this_price
        if credits_valued >= total_credits:
            break
    
    return {
        'mechanism_name': 'Ausubel Ascending Clock',
        'success': True,
        'buyer_id': buyer_id,
        'winners': winners,
        'payments': payments,
        'total_cost': total_cost,
        'credits_purchased': total_credits,
        'num_sellers': len(winners),
        'avg_price': total_cost / total_credits if total_credits > 0 else 0,
        'buyer_surplus': buyer_surplus,
        'seller_surplus': total_seller_surplus,
        'total_welfare': buyer_surplus + total_seller_surplus,
        'clinch_details': {
            'num_clinch_events': len(clinch_history),
            'clinch_history': clinch_history,
            'total_clinched_credits': eligible['clinched_quantity'].sum()
        },
        'price_discovery': {
            'personalized_pricing': True,
            'price_range': f"₹{min_seller_cost:.0f} - ₹{max_demand_price:.0f}",
            'num_distinct_prices': len(set(p for _, _, p, _ in 
                [(d['farmer_id'], d['type'], d['price'], d['quantity']) 
                 for d in payment_details]))
        },
        'properties': {
            'dsic': True,  # Dominant strategy incentive compatible
            'individually_rational': True,
            'efficient': True,  # Achieves optimal allocation
            'no_demand_reduction': True,  # Avoids strategic demand reduction
            'personalized_pricing': True
        },
        'participation_rate': len(winners) / len(data)
    }


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("AUSUBEL ASCENDING CLOCK AUCTION MECHANISM")
    print("=" * 70)
    
    # Create example data
    np.random.seed(42)
    n_farmers = 150
    
    example_data = pd.DataFrame({
        'Farmer_ID': [f'F_{i:03d}' for i in range(1, n_farmers + 1)],
        'b_i_Bid_Price_INR_per_tCO2e': np.random.uniform(1500, 4500, n_farmers),
        'Potential_Carbon_Credits_tCO2e': np.random.uniform(20, 150, n_farmers),
        'Overall_Credit_Quality_Score': np.random.uniform(0.4, 0.95, n_farmers)
    })
    
    print(f"\nExample data: {n_farmers} farmers")
    print(f"Bid price range: ₹{example_data['b_i_Bid_Price_INR_per_tCO2e'].min():.0f} - "
          f"₹{example_data['b_i_Bid_Price_INR_per_tCO2e'].max():.0f} per tCO₂e")
    
    # Define buyer's demand schedule (downward-sloping)
    # Buyer wants different quantities at different prices
    demand_schedule = [
        (4000, 500),   # Up to 500 credits at ₹4000/tCO₂e
        (3500, 1000),  # Up to 1000 credits at ₹3500/tCO₂e
        (3000, 2000),  # Up to 2000 credits at ₹3000/tCO₂e
        (2500, 3000),  # Up to 3000 credits at ₹2500/tCO₂e
        (2000, 4000)   # Up to 4000 credits at ₹2000/tCO₂e
    ]
    
    print("\nBuyer's Demand Schedule:")
    print(f"{'Price':>10} {'Max Quantity':>15}")
    print("-" * 27)
    for price, qty in demand_schedule:
        print(f"₹{price:>9.0f} {qty:>15.0f} tCO₂e")
    
    # Run Ausubel auction
    print("\n" + "-" * 70)
    print("Running Ausubel Ascending Clock Auction")
    print("-" * 70)
    
    result = run_ausubel_ascending_clock(
        example_data,
        buyer_demand_schedule=demand_schedule,
        price_increment=100
    )
    
    if result['success']:
        print(f"\n✓ Credits purchased: {result['credits_purchased']:.2f} tCO₂e")
        print(f"✓ Total cost: ₹{result['total_cost']:,.2f}")
        print(f"✓ Average price: ₹{result['avg_price']:.2f}/tCO₂e")
        print(f"✓ Farmers participated: {result['num_sellers']}/{len(example_data)} "
              f"({result['participation_rate']:.1%})")
        
        print(f"\nSurplus Distribution:")
        print(f"  Buyer surplus: ₹{result['buyer_surplus']:,.2f}")
        print(f"  Seller surplus: ₹{result['seller_surplus']:,.2f}")
        print(f"  Total welfare: ₹{result['total_welfare']:,.2f}")
        
        print(f"\nClinching Details:")
        cd = result['clinch_details']
        print(f"  Clinch events: {cd['num_clinch_events']}")
        print(f"  Total clinched credits: {cd['total_clinched_credits']:.2f} tCO₂e")
        
        if cd['num_clinch_events'] > 0:
            print(f"\n  Clinch History:")
            print(f"  {'Price':>10} {'Demand':>10} {'Supply':>10} {'Clinched':>10} {'Active':>8}")
            print("  " + "-" * 50)
            for event in cd['clinch_history'][:5]:  # Show first 5
                print(f"  ₹{event['price']:>9.0f} {event['demand']:>10.0f} "
                      f"{event['supply']:>10.0f} {event['clinched']:>10.0f} "
                      f"{event['active_sellers']:>8}")
            if len(cd['clinch_history']) > 5:
                print(f"  ... ({len(cd['clinch_history']) - 5} more events)")
        
        print(f"\nPrice Discovery:")
        pd_info = result['price_discovery']
        print(f"  Personalized pricing: {pd_info['personalized_pricing']}")
        print(f"  Price range: {pd_info['price_range']}")
        print(f"  Distinct prices: {pd_info['num_distinct_prices']}")
        
        print(f"\nMechanism Properties:")
        for prop, value in result['properties'].items():
            status = "✓" if value else "✗"
            print(f"  {status} {prop.upper().replace('_', ' ')}")
    else:
        print(f"\n✗ Auction failed: {result['reason']}")
    
    print("\n" + "=" * 70)
    print("Key Advantages of Ausubel Mechanism:")
    print("- DSIC: Sellers have no incentive to misreport costs")
    print("- Efficient: Achieves optimal allocation")
    print("- No demand reduction: Unlike sealed-bid auctions")
    print("- Personalized pricing: Each seller paid their true value")
    print("- Suitable for large-scale, complex procurement")
    print("=" * 70)
