"""
Baseline 1: Naive Flat Posted Price (No Optimization)
=====================================================

This is the "project developer style" baseline mechanism.

Mechanism:
- Buyer announces a single price P₀ per tCO₂e (e.g., average market price ≈ ₹2,700/t)
- Any farmer with true cost c_i ≤ P₀ is eligible
- Buyer buys from everyone eligible until:
  * Budget runs out (if budget constraint exists), using first-come-first-served/random order
  * OR buys all if no budget constraint

Properties:
- Simplest possible mechanism
- No optimization
- No strategic considerations
- Transparent and easy to understand
- Used by many project developers in practice

Author: VCM Research Team
Date: 2024
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional


def run_baseline_flat_posted_price(
    data: pd.DataFrame,
    posted_price: float = 2700.0,
    budget_max: Optional[float] = None,
    target_credits: Optional[float] = None,
    random_seed: int = 42
) -> Dict:
    """
    Baseline: Flat posted price mechanism (project developer style).
    
    Rule:
    1. Announce single price P₀ per tCO₂e
    2. Accept all farmers with bid b_i ≤ P₀
    3. If budget constraint exists, buy in random order until budget exhausted
    4. Otherwise, buy from all eligible farmers
    
    Args:
        data: Farmer DataFrame with columns:
            - Farmer_ID
            - b_i_Bid_Price_INR_per_tCO2e (farmer's minimum acceptable price)
            - Potential_Carbon_Credits_tCO2e
        posted_price: Fixed price offered per tCO₂e (default: ₹2,700)
        budget_max: Maximum budget (optional). If None, buy all eligible.
        target_credits: Target credits (optional, for tracking only)
        random_seed: Seed for random ordering (if budget constrained)
    
    Returns:
        dict with:
            - mechanism_name: str
            - posted_price: float
            - winners: list of Farmer_IDs
            - payments: dict {Farmer_ID: payment_amount}
            - total_cost: float
            - credits_purchased: float
            - num_sellers: int
            - avg_price: float (always equals posted_price)
            - budget_exhausted: bool (if budget constraint exists)
            - target_met: bool (if target specified)
    """
    
    # Find all eligible farmers (those willing to sell at posted price)
    eligible = data[data['b_i_Bid_Price_INR_per_tCO2e'] <= posted_price].copy()
    
    if len(eligible) == 0:
        return {
            'mechanism_name': 'Baseline Flat Posted Price',
            'posted_price': posted_price,
            'success': False,
            'reason': 'No farmers willing to sell at posted price',
            'winners': [],
            'payments': {},
            'total_cost': 0.0,
            'credits_purchased': 0.0,
            'num_sellers': 0,
            'avg_price': 0.0,
            'budget_exhausted': False,
            'target_met': False
        }
    
    # If no budget constraint, buy from all eligible
    if budget_max is None:
        winners = eligible['Farmer_ID'].tolist()
        credits = eligible['Potential_Carbon_Credits_tCO2e'].values
        
        payments = {
            farmer_id: posted_price * credit
            for farmer_id, credit in zip(winners, credits)
        }
        
        total_cost = sum(payments.values())
        total_credits = sum(credits)
        
        return {
            'mechanism_name': 'Baseline Flat Posted Price',
            'posted_price': posted_price,
            'success': True,
            'winners': winners,
            'payments': payments,
            'total_cost': total_cost,
            'credits_purchased': total_credits,
            'num_sellers': len(winners),
            'avg_price': posted_price,
            'budget_exhausted': False,
            'target_met': total_credits >= target_credits if target_credits else True,
            'participation_rate': len(winners) / len(data)
        }
    
    # Budget constraint exists: Random first-come-first-served
    np.random.seed(random_seed)
    eligible = eligible.sample(frac=1.0).reset_index(drop=True)  # Randomize order
    
    cumulative_cost = 0.0
    cumulative_credits = 0.0
    winners = []
    payments = {}
    
    for idx, row in eligible.iterrows():
        farmer_id = row['Farmer_ID']
        credits = row['Potential_Carbon_Credits_tCO2e']
        cost = posted_price * credits
        
        if cumulative_cost + cost <= budget_max:
            winners.append(farmer_id)
            payments[farmer_id] = cost
            cumulative_cost += cost
            cumulative_credits += credits
        else:
            # Budget exhausted
            break
    
    budget_exhausted = (cumulative_cost >= budget_max * 0.999)  # Within 0.1% of budget
    
    return {
        'mechanism_name': 'Baseline Flat Posted Price',
        'posted_price': posted_price,
        'success': True,
        'winners': winners,
        'payments': payments,
        'total_cost': cumulative_cost,
        'credits_purchased': cumulative_credits,
        'num_sellers': len(winners),
        'avg_price': posted_price,
        'budget_exhausted': budget_exhausted,
        'budget_utilization': cumulative_cost / budget_max,
        'target_met': cumulative_credits >= target_credits if target_credits else None,
        'participation_rate': len(winners) / len(data),
        'eligible_farmers_excluded': len(eligible) - len(winners)
    }


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("BASELINE: Naive Flat Posted Price Mechanism")
    print("=" * 70)
    
    # Create example data
    np.random.seed(42)
    n_farmers = 100
    
    example_data = pd.DataFrame({
        'Farmer_ID': [f'F_{i:03d}' for i in range(1, n_farmers + 1)],
        'b_i_Bid_Price_INR_per_tCO2e': np.random.uniform(1500, 4000, n_farmers),
        'Potential_Carbon_Credits_tCO2e': np.random.uniform(20, 150, n_farmers)
    })
    
    print(f"\nExample data: {n_farmers} farmers")
    print(f"Bid price range: ₹{example_data['b_i_Bid_Price_INR_per_tCO2e'].min():.0f} - "
          f"₹{example_data['b_i_Bid_Price_INR_per_tCO2e'].max():.0f} per tCO₂e")
    
    # Scenario 1: No budget constraint
    print("\n" + "-" * 70)
    print("Scenario 1: No Budget Constraint")
    print("-" * 70)
    
    result1 = run_baseline_flat_posted_price(
        example_data,
        posted_price=2700,
        target_credits=3000
    )
    
    if result1['success']:
        print(f"✓ Posted price: ₹{result1['posted_price']:.2f}/tCO₂e")
        print(f"✓ Farmers participated: {result1['num_sellers']}/{len(example_data)}")
        print(f"✓ Credits purchased: {result1['credits_purchased']:.2f} tCO₂e")
        print(f"✓ Total cost: ₹{result1['total_cost']:,.2f}")
        print(f"✓ Target met: {result1['target_met']}")
        print(f"✓ Participation rate: {result1['participation_rate']:.1%}")
    
    # Scenario 2: With budget constraint
    print("\n" + "-" * 70)
    print("Scenario 2: With Budget Constraint")
    print("-" * 70)
    
    result2 = run_baseline_flat_posted_price(
        example_data,
        posted_price=2700,
        budget_max=500000,
        target_credits=3000
    )
    
    if result2['success']:
        print(f"✓ Posted price: ₹{result2['posted_price']:.2f}/tCO₂e")
        print(f"✓ Budget: ₹{500000:,.0f}")
        print(f"✓ Farmers participated: {result2['num_sellers']}/{len(example_data)}")
        print(f"✓ Credits purchased: {result2['credits_purchased']:.2f} tCO₂e")
        print(f"✓ Total cost: ₹{result2['total_cost']:,.2f}")
        print(f"✓ Budget utilization: {result2['budget_utilization']:.1%}")
        print(f"✓ Budget exhausted: {result2['budget_exhausted']}")
        print(f"✓ Eligible farmers excluded: {result2['eligible_farmers_excluded']}")
    
    print("\n" + "=" * 70)
