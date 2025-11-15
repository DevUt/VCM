"""
Posted-Price VCG Mechanism
===========================

Type 4: Price-Taking Buyer with Posted Price

This buyer announces a fixed price and accepts all farmers willing to sell
at or below that price. This is a farmer-friendly mechanism that generates
surplus for efficient farmers.

Mechanism:
- Buyer announces fixed price P_posted per tCO₂e
- Accept all farmers where bid b_i ≤ P_posted
- Pay each farmer P_posted × credits_i (uniform pricing)

Properties:
- Simple and transparent
- No strategic gaming needed by farmers
- Generates farmer surplus (farmers with cost < P_posted gain surplus)
- Individual rationality for both sides
- No Bertrand-style competition among sellers

Use Cases:
- Development-focused buyers (NGOs, impact investors)
- Buyers prioritizing farmer welfare
- Simplified procurement for small-scale programs
- Markets with standardized pricing expectations

Comparison to VCG:
- Simpler than full VCG (no need to compute marginal contributions)
- Uniform pricing (everyone gets same price)
- Farmer surplus = (P_posted - cost_i) × credits_i for each farmer

Author: VCM Research Team
Date: 2024
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional


def run_posted_price_vcg(
    data: pd.DataFrame,
    posted_price: float,
    budget_max: Optional[float] = None,
    min_quality: float = 0.0
) -> Dict:
    """
    Posted-price VCG mechanism (farmer-friendly uniform pricing).
    
    Mechanism:
    1. Announce fixed price P_posted
    2. Accept all farmers with bid b_i ≤ P_posted (and quality ≥ min_quality)
    3. Pay each farmer P_posted × credits_i
    4. If budget constraint exists, select randomly among eligible until budget exhausted
    
    Args:
        data: Farmer DataFrame with columns:
            - Farmer_ID
            - b_i_Bid_Price_INR_per_tCO2e (minimum acceptable price)
            - Potential_Carbon_Credits_tCO2e
            - Overall_Credit_Quality_Score (optional)
        posted_price: Fixed price offered per tCO₂e
        budget_max: Optional budget constraint
        min_quality: Minimum quality threshold (default: 0.0)
    
    Returns:
        dict with:
            - mechanism_name: str
            - winners: list of Farmer_IDs
            - payments: dict {Farmer_ID: payment}
            - total_cost: float
            - credits_purchased: float
            - posted_price: float
            - total_farmer_surplus: float (sum of all farmer surpluses)
            - avg_farmer_surplus: float (average per farmer)
            - participation_rate: float
    """
    
    # Filter by quality if needed
    eligible = data.copy()
    if 'Overall_Credit_Quality_Score' in eligible.columns:
        eligible = eligible[eligible['Overall_Credit_Quality_Score'] >= min_quality]
    
    # Accept all farmers willing to sell at posted price
    willing = eligible[eligible['b_i_Bid_Price_INR_per_tCO2e'] <= posted_price].copy()
    
    if len(willing) == 0:
        return {
            'mechanism_name': 'Posted-Price VCG',
            'success': False,
            'reason': 'No farmers willing to sell at posted price',
            'posted_price': posted_price,
            'winners': [],
            'payments': {},
            'total_cost': 0.0,
            'credits_purchased': 0.0,
            'num_sellers': 0,
            'total_farmer_surplus': 0.0,
            'avg_farmer_surplus': 0.0,
            'participation_rate': 0.0
        }
    
    # If budget constraint, may need to select subset
    if budget_max is not None:
        # Shuffle to ensure fairness (random selection if budget insufficient)
        willing = willing.sample(frac=1.0, random_state=42).reset_index(drop=True)
        
        cumulative_cost = 0.0
        selected_indices = []
        
        for idx, row in willing.iterrows():
            cost = posted_price * row['Potential_Carbon_Credits_tCO2e']
            if cumulative_cost + cost <= budget_max:
                selected_indices.append(idx)
                cumulative_cost += cost
            else:
                break
        
        willing = willing.loc[selected_indices]
    
    # Calculate payments and surplus
    winners = willing['Farmer_ID'].tolist()
    payments = {}
    total_cost = 0.0
    total_credits = 0.0
    total_farmer_surplus = 0.0
    
    for idx, row in willing.iterrows():
        farmer_id = row['Farmer_ID']
        credits = row['Potential_Carbon_Credits_tCO2e']
        bid_price = row['b_i_Bid_Price_INR_per_tCO2e']
        
        # Pay posted price for all credits
        payment = posted_price * credits
        payments[farmer_id] = payment
        total_cost += payment
        total_credits += credits
        
        # Farmer surplus: (posted_price - bid_price) × credits
        # This is the gain the farmer makes above their minimum acceptable price
        farmer_surplus = (posted_price - bid_price) * credits
        total_farmer_surplus += farmer_surplus
    
    return {
        'mechanism_name': 'Posted-Price VCG',
        'success': True,
        'winners': winners,
        'payments': payments,
        'total_cost': total_cost,
        'credits_purchased': total_credits,
        'num_sellers': len(winners),
        'avg_price': posted_price,  # Uniform pricing
        'posted_price': posted_price,
        'total_farmer_surplus': total_farmer_surplus,
        'avg_farmer_surplus': total_farmer_surplus / len(winners) if len(winners) > 0 else 0,
        'participation_rate': len(winners) / len(data),
        'budget_used': total_cost,
        'budget_utilization': total_cost / budget_max if budget_max else None
    }


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("POSTED-PRICE VCG MECHANISM")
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
    
    # Scenario 1: Posted price without budget constraint
    print("\n" + "-" * 70)
    print("Scenario 1: No Budget Constraint")
    print("-" * 70)
    
    result1 = run_posted_price_vcg(
        example_data,
        posted_price=2700
    )
    
    if result1['success']:
        print(f"\n✓ Posted price: ₹{result1['posted_price']:.2f}/tCO₂e")
        print(f"✓ Farmers participated: {result1['num_sellers']}/{len(example_data)} "
              f"({result1['participation_rate']:.1%})")
        print(f"✓ Credits purchased: {result1['credits_purchased']:.2f} tCO₂e")
        print(f"✓ Total cost: ₹{result1['total_cost']:,.2f}")
        print(f"✓ Total farmer surplus: ₹{result1['total_farmer_surplus']:,.2f}")
        print(f"✓ Average farmer surplus: ₹{result1['avg_farmer_surplus']:,.2f} per farmer")
        
        # Calculate surplus percentage
        surplus_pct = result1['total_farmer_surplus'] / result1['total_cost'] * 100
        print(f"✓ Farmer surplus as % of cost: {surplus_pct:.1%}")
    
    # Scenario 2: With budget constraint
    print("\n" + "-" * 70)
    print("Scenario 2: With Budget Constraint")
    print("-" * 70)
    
    result2 = run_posted_price_vcg(
        example_data,
        posted_price=2700,
        budget_max=500000
    )
    
    if result2['success']:
        print(f"\n✓ Posted price: ₹{result2['posted_price']:.2f}/tCO₂e")
        print(f"✓ Budget: ₹{500000:,.0f}")
        print(f"✓ Budget utilization: {result2['budget_utilization']:.1%}")
        print(f"✓ Farmers participated: {result2['num_sellers']}")
        print(f"✓ Credits purchased: {result2['credits_purchased']:.2f} tCO₂e")
        print(f"✓ Total cost: ₹{result2['total_cost']:,.2f}")
        print(f"✓ Total farmer surplus: ₹{result2['total_farmer_surplus']:,.2f}")
    
    # Scenario 3: With quality filter
    print("\n" + "-" * 70)
    print("Scenario 3: With Quality Filter")
    print("-" * 70)
    
    result3 = run_posted_price_vcg(
        example_data,
        posted_price=3000,
        min_quality=0.7
    )
    
    if result3['success']:
        print(f"\n✓ Posted price: ₹{result3['posted_price']:.2f}/tCO₂e")
        print(f"✓ Minimum quality: 0.7")
        print(f"✓ High-quality farmers participated: {result3['num_sellers']}")
        print(f"✓ Credits purchased: {result3['credits_purchased']:.2f} tCO₂e")
        print(f"✓ Total farmer surplus: ₹{result3['total_farmer_surplus']:,.2f}")
    
    # Comparison of different posted prices
    print("\n" + "-" * 70)
    print("Comparison: Different Posted Prices")
    print("-" * 70)
    
    prices_to_test = [2000, 2500, 3000, 3500]
    print(f"\n{'Price':>8} {'Farmers':>8} {'Credits':>10} {'Cost':>12} {'Surplus':>12}")
    print("-" * 60)
    
    for price in prices_to_test:
        result = run_posted_price_vcg(example_data, posted_price=price)
        if result['success']:
            print(f"₹{price:>7.0f} {result['num_sellers']:>8} "
                  f"{result['credits_purchased']:>10.1f} "
                  f"₹{result['total_cost']:>11,.0f} "
                  f"₹{result['total_farmer_surplus']:>11,.0f}")
    
    print("\n" + "=" * 70)
    print("Note: Higher posted prices attract more farmers and generate more surplus")
    print("=" * 70)
