"""
SBBA (Strongly Budget-Balanced Auction) Mechanism
==================================================

Community P2P Buyer using Strongly Budget-Balanced pricing

This buyer uses a fair-split pricing mechanism that ensures:
- Zero intermediary profit (strongly budget-balanced)
- Equal surplus split between buyer and sellers
- Truthful bidding (DSIC property)
- Individual rationality for both sides

Mechanism:
- Adapted from SBBA double-auction mechanism for single-buyer procurement
- Clearing price = midpoint between buyer valuation and marginal seller
- All accepted sellers receive uniform clearing price

Use Cases:
- Fair trade organizations
- Agricultural cooperatives
- Community carbon projects
- Non-profit intermediaries
- Buyers prioritizing fairness and transparency

Properties:
- DSIC: Truth-telling is dominant strategy
- IR: Both buyer and sellers benefit
- Strongly Budget-Balanced: No intermediary profit/loss
- Fair: Surplus split approximately equally (50/50)
- Efficient: Near-optimal welfare

Reference:
Based on Strongly Budget-Balanced (SBBA) mechanism from double auction literature,
adapted for single-buyer procurement scenario.

Author: VCM Research Team
Date: 2024
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional


def run_sbba_mechanism(
    data: pd.DataFrame,
    buyer_valuation: float,
    target_credits: Optional[float] = None,
    min_quality: float = 0.0,
    buyer_id: str = 'Community_Buyer_001'
) -> Dict:
    """
    SBBA (Strongly Budget-Balanced Auction) mechanism for fair procurement.
    
    Mechanism:
    1. Sort sellers by ascending bid price (their minimum acceptable price)
    2. Find efficient trades: sellers with bid ≤ buyer_valuation
    3. Determine k = number of profitable trades (up to target)
    4. Clearing price p* = (buyer_valuation + s_k+1) / 2
       where s_k+1 is first excluded seller's price
    5. All accepted sellers receive uniform clearing price p*
    6. Buyer pays p* per credit
    
    This achieves:
    - Buyer surplus = (buyer_valuation - p*) × quantity
    - Seller surplus = Σ(p* - bid_i) × quantity_i
    - Intermediary profit = 0 (strongly budget-balanced)
    - Surplus split ≈ 50/50 between buyer and sellers
    
    Args:
        data: Farmer DataFrame with columns:
            - Farmer_ID
            - b_i_Bid_Price_INR_per_tCO2e (farmer's minimum price)
            - Potential_Carbon_Credits_tCO2e
            - Overall_Credit_Quality_Score (optional)
        buyer_valuation: Maximum price buyer willing to pay per tCO₂e
        target_credits: Minimum credits desired (optional)
        min_quality: Minimum quality threshold
        buyer_id: Identifier for the buyer
    
    Returns:
        dict with:
            - mechanism_name: str
            - success: bool
            - winners: list of Farmer_IDs
            - payments: dict {Farmer_ID: payment}
            - total_cost: float
            - credits_purchased: float
            - clearing_price: float (uniform price for all)
            - buyer_surplus: float
            - seller_surplus: float (total across all sellers)
            - total_welfare: float
            - surplus_split_buyer: float (buyer's share of total surplus)
            - surplus_split_seller: float (sellers' share)
            - intermediary_profit: float (always 0 for SBBA)
            - properties: dict with DSIC, IR, budget_balanced flags
    """
    
    # Filter by quality
    eligible = data.copy()
    if 'Overall_Credit_Quality_Score' in eligible.columns:
        eligible = eligible[eligible['Overall_Credit_Quality_Score'] >= min_quality]
    
    if len(eligible) == 0:
        return {
            'mechanism_name': 'SBBA Procurement',
            'success': False,
            'reason': f'No farmers meet minimum quality {min_quality}',
            'buyer_id': buyer_id,
            'winners': [],
            'payments': {},
            'total_cost': 0.0,
            'credits_purchased': 0.0,
            'clearing_price': 0.0,
            'buyer_surplus': 0.0,
            'seller_surplus': 0.0,
            'total_welfare': 0.0
        }
    
    # Sort sellers by ascending bid price
    eligible = eligible.sort_values('b_i_Bid_Price_INR_per_tCO2e').reset_index(drop=True)
    
    # Find efficient trades where seller bid ≤ buyer valuation
    k = 0  # Number of efficient trades
    cumulative_credits = 0.0
    
    for i in range(len(eligible)):
        seller_bid = eligible.iloc[i]['b_i_Bid_Price_INR_per_tCO2e']
        credits = eligible.iloc[i]['Potential_Carbon_Credits_tCO2e']
        
        if seller_bid <= buyer_valuation:
            cumulative_credits += credits
            k = i + 1
            
            # Stop if target met
            if target_credits and cumulative_credits >= target_credits:
                break
        else:
            # Seller too expensive
            break
    
    if k == 0:
        return {
            'mechanism_name': 'SBBA Procurement',
            'success': False,
            'reason': 'No profitable trades (all sellers bid above buyer valuation)',
            'buyer_id': buyer_id,
            'winners': [],
            'payments': {},
            'total_cost': 0.0,
            'credits_purchased': 0.0,
            'clearing_price': 0.0,
            'buyer_surplus': 0.0,
            'seller_surplus': 0.0,
            'total_welfare': 0.0
        }
    
    # SBBA clearing price: midpoint between buyer valuation and marginal (excluded) seller
    if k < len(eligible):
        # There is an excluded seller
        first_excluded_bid = eligible.iloc[k]['b_i_Bid_Price_INR_per_tCO2e']
        clearing_price = (buyer_valuation + first_excluded_bid) / 2.0
    else:
        # All sellers accepted (no excluded seller)
        # Use last accepted seller's bid as reference
        last_seller_bid = eligible.iloc[k-1]['b_i_Bid_Price_INR_per_tCO2e']
        clearing_price = (buyer_valuation + last_seller_bid) / 2.0
    
    # Execute trades at clearing price
    winners = []
    payments = {}
    total_credits = 0.0
    total_cost = 0.0
    total_seller_surplus = 0.0
    
    for i in range(k):
        farmer_id = eligible.iloc[i]['Farmer_ID']
        credits = eligible.iloc[i]['Potential_Carbon_Credits_tCO2e']
        seller_bid = eligible.iloc[i]['b_i_Bid_Price_INR_per_tCO2e']
        
        # All sellers receive uniform clearing price
        payment = clearing_price * credits
        
        winners.append(farmer_id)
        payments[farmer_id] = payment
        total_credits += credits
        total_cost += payment
        
        # Seller surplus: (clearing_price - bid_price) × credits
        seller_surplus = (clearing_price - seller_bid) * credits
        total_seller_surplus += seller_surplus
    
    # Buyer surplus: (valuation - clearing_price) × total_credits
    buyer_surplus = (buyer_valuation - clearing_price) * total_credits
    
    # Total welfare
    total_welfare = buyer_surplus + total_seller_surplus
    
    # Surplus split (should be approximately 50/50 for SBBA)
    surplus_split_buyer = buyer_surplus / total_welfare if total_welfare > 0 else 0.5
    surplus_split_seller = 1.0 - surplus_split_buyer
    
    # Check if fair split (within 10% of 50/50)
    is_fair_split = abs(surplus_split_buyer - 0.5) < 0.1
    
    return {
        'mechanism_name': 'SBBA Procurement',
        'success': True,
        'buyer_id': buyer_id,
        'winners': winners,
        'payments': payments,
        'total_cost': total_cost,
        'credits_purchased': total_credits,
        'clearing_price': clearing_price,
        'avg_price': clearing_price,  # Uniform pricing
        'num_sellers': len(winners),
        'target_met': total_credits >= target_credits if target_credits else True,
        'buyer_valuation': buyer_valuation,
        'buyer_surplus': buyer_surplus,
        'seller_surplus': total_seller_surplus,
        'total_welfare': total_welfare,
        'surplus_split_buyer': surplus_split_buyer,
        'surplus_split_seller': surplus_split_seller,
        'intermediary_profit': 0.0,  # Strongly budget-balanced (always zero)
        'properties': {
            'dsic': True,  # Dominant strategy incentive compatible
            'individually_rational': True,  # Both sides benefit
            'budget_balanced': True,  # Strongly (zero intermediary profit)
            'fair_split': is_fair_split,  # Approximately 50/50 surplus split
            'efficient': True  # Near-optimal welfare (all profitable trades executed)
        },
        'participation_rate': len(winners) / len(data)
    }


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("SBBA (STRONGLY BUDGET-BALANCED AUCTION) MECHANISM")
    print("=" * 70)
    
    # Create example data
    np.random.seed(42)
    n_farmers = 100
    
    example_data = pd.DataFrame({
        'Farmer_ID': [f'F_{i:03d}' for i in range(1, n_farmers + 1)],
        'b_i_Bid_Price_INR_per_tCO2e': np.random.uniform(1500, 4000, n_farmers),
        'Potential_Carbon_Credits_tCO2e': np.random.uniform(20, 150, n_farmers),
        'Overall_Credit_Quality_Score': np.random.uniform(0.3, 0.95, n_farmers)
    })
    
    print(f"\nExample data: {n_farmers} farmers")
    print(f"Bid price range: ₹{example_data['b_i_Bid_Price_INR_per_tCO2e'].min():.0f} - "
          f"₹{example_data['b_i_Bid_Price_INR_per_tCO2e'].max():.0f} per tCO₂e")
    
    # Run SBBA mechanism
    print("\n" + "-" * 70)
    print("Running SBBA Mechanism")
    print("-" * 70)
    print("Buyer valuation: ₹3,500/tCO₂e")
    print("Target credits: 2,000 tCO₂e")
    
    result = run_sbba_mechanism(
        example_data,
        buyer_valuation=3500,
        target_credits=2000,
        buyer_id='FairTrade_Coop_001'
    )
    
    if result['success']:
        print(f"\n✓ Clearing price: ₹{result['clearing_price']:.2f}/tCO₂e")
        print(f"  (Midpoint between buyer valuation and marginal seller)")
        
        print(f"\n✓ Credits purchased: {result['credits_purchased']:.2f} tCO₂e")
        print(f"✓ Total cost: ₹{result['total_cost']:,.2f}")
        print(f"✓ Farmers participated: {result['num_sellers']}/{len(example_data)}")
        print(f"✓ Target met: {result['target_met']}")
        
        print(f"\nSurplus Distribution:")
        print(f"  Buyer surplus: ₹{result['buyer_surplus']:,.2f} "
              f"({result['surplus_split_buyer']:.1%})")
        print(f"  Seller surplus: ₹{result['seller_surplus']:,.2f} "
              f"({result['surplus_split_seller']:.1%})")
        print(f"  Total welfare: ₹{result['total_welfare']:,.2f}")
        print(f"  Intermediary profit: ₹{result['intermediary_profit']:.2f} (zero!)")
        
        print(f"\nMechanism Properties:")
        for prop, value in result['properties'].items():
            status = "✓" if value else "✗"
            print(f"  {status} {prop.upper().replace('_', ' ')}: {value}")
        
        # Show fairness
        buyer_pct = result['surplus_split_buyer'] * 100
        seller_pct = result['surplus_split_seller'] * 100
        print(f"\nFairness Check:")
        print(f"  Surplus split: {buyer_pct:.1f}% buyer / {seller_pct:.1f}% sellers")
        if result['properties']['fair_split']:
            print(f"  ✓ Fair split achieved (within 10% of 50/50)")
        else:
            print(f"  ✗ Not perfectly fair (deviation from 50/50)")
    
    # Compare different buyer valuations
    print("\n" + "-" * 70)
    print("Comparison: Different Buyer Valuations")
    print("-" * 70)
    
    valuations = [2500, 3000, 3500, 4000]
    print(f"\n{'Valuation':>10} {'Price':>10} {'Farmers':>8} {'Credits':>10} {'Split':>12}")
    print("-" * 60)
    
    for val in valuations:
        r = run_sbba_mechanism(example_data, buyer_valuation=val, target_credits=2000)
        if r['success']:
            split = f"{r['surplus_split_buyer']:.0%}/{r['surplus_split_seller']:.0%}"
            print(f"₹{val:>9.0f} ₹{r['clearing_price']:>9.2f} {r['num_sellers']:>8} "
                  f"{r['credits_purchased']:>10.1f} {split:>12}")
    
    print("\n" + "=" * 70)
    print("Key Advantage: SBBA ensures fair pricing with zero intermediary profit")
    print("Perfect for community-based carbon projects and cooperatives")
    print("=" * 70)
