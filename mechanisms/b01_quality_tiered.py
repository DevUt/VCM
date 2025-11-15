"""
Quality-Tiered Buyer Mechanism
===============================

Type 5: Quality-Differentiated Buyer using Multi-Tier Pricing

This buyer values credit quality and pays differentiated prices based on
quality tiers (e.g., Premium, Standard, Basic).

Mechanism:
- Assign farmers to quality tiers based on Overall_Credit_Quality_Score
- Pay tier-specific prices
- Farmers participate if tier price ≥ their bid price

Use Cases:
- Corporate buyers with ESG reporting requirements
- Buyers seeking high-quality credits for brand reputation
- Markets with established quality standards

Properties:
- Simple and transparent tier structure
- Encourages quality improvement
- No gaming (posted tier prices)
- Individual rationality (farmers choose to participate)

Author: VCM Research Team
Date: 2024
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional


def run_quality_tiered_auction(
    data: pd.DataFrame,
    tier_config: Dict[str, Dict[str, float]],
    budget_max: Optional[float] = None
) -> Dict:
    """
    Quality-tiered multi-tier pricing mechanism.
    
    Mechanism:
    1. Assign each farmer to highest eligible quality tier
    2. Offer tier-specific price to each farmer
    3. Farmers participate if tier_price ≥ their bid price
    4. If budget constraint exists, prioritize higher quality tiers
    
    Args:
        data: Farmer DataFrame with columns:
            - Farmer_ID
            - b_i_Bid_Price_INR_per_tCO2e (farmer's minimum price)
            - Potential_Carbon_Credits_tCO2e
            - Overall_Credit_Quality_Score (0-1 scale)
        tier_config: Dict of {tier_name: {'price': float, 'min_quality': float}}
            Example:
                {
                    'Premium': {'price': 3500, 'min_quality': 0.75},
                    'Standard': {'price': 2500, 'min_quality': 0.50},
                    'Basic': {'price': 1500, 'min_quality': 0.25}
                }
        budget_max: Optional budget constraint
    
    Returns:
        dict with:
            - mechanism_name: str
            - winners_by_tier: dict {tier_name: [Farmer_IDs]}
            - payments: dict {Farmer_ID: payment}
            - total_cost: float
            - credits_purchased: float
            - tier_statistics: detailed stats per tier
            - avg_quality: overall quality of purchased credits
            - quality_weighted_avg_price: average price per credit
    """
    
    eligible = data.copy()
    
    # Assign each farmer to highest eligible tier
    def assign_tier(quality_score):
        """Assign farmer to highest tier they qualify for."""
        for tier_name, config in sorted(
            tier_config.items(), 
            key=lambda x: x[1]['min_quality'], 
            reverse=True  # Check highest quality tiers first
        ):
            if quality_score >= config['min_quality']:
                return tier_name
        return None  # Below all tier thresholds
    
    eligible['tier'] = eligible['Overall_Credit_Quality_Score'].apply(assign_tier)
    eligible['tier_price'] = eligible['tier'].apply(
        lambda t: tier_config[t]['price'] if t is not None else 0
    )
    
    # Farmers participate if tier price ≥ their bid price
    participants = eligible[
        (eligible['tier'].notna()) &
        (eligible['tier_price'] >= eligible['b_i_Bid_Price_INR_per_tCO2e'])
    ].copy()
    
    if len(participants) == 0:
        return {
            'mechanism_name': 'Quality-Tiered Auction',
            'success': False,
            'reason': 'No farmers willing to participate at tier prices',
            'winners_by_tier': {},
            'payments': {},
            'total_cost': 0.0,
            'credits_purchased': 0.0,
            'tier_statistics': {},
            'avg_quality': 0.0,
            'quality_weighted_avg_price': 0.0
        }
    
    # If budget constraint, prioritize higher quality (higher price) tiers
    if budget_max is not None:
        # Sort by tier price descending (higher quality first)
        participants = participants.sort_values('tier_price', ascending=False)
        
        cumulative_cost = 0.0
        selected_indices = []
        
        for idx, row in participants.iterrows():
            cost = row['tier_price'] * row['Potential_Carbon_Credits_tCO2e']
            if cumulative_cost + cost <= budget_max:
                selected_indices.append(idx)
                cumulative_cost += cost
            else:
                break
        
        participants = participants.loc[selected_indices]
    
    # Collect results by tier
    winners = {}
    payments = {}
    total_cost = 0.0
    total_credits = 0.0
    tier_stats = {}
    
    for tier_name in tier_config.keys():
        tier_farmers = participants[participants['tier'] == tier_name]
        winners[tier_name] = tier_farmers['Farmer_ID'].tolist()
        
        tier_cost = 0.0
        tier_credits = 0.0
        
        for idx, row in tier_farmers.iterrows():
            farmer_id = row['Farmer_ID']
            credits = row['Potential_Carbon_Credits_tCO2e']
            payment = row['tier_price'] * credits
            
            payments[farmer_id] = payment
            total_cost += payment
            tier_cost += payment
            tier_credits += credits
            total_credits += credits
        
        # Statistics for this tier
        if len(tier_farmers) > 0:
            tier_stats[tier_name] = {
                'num_sellers': len(tier_farmers),
                'credits': tier_credits,
                'cost': tier_cost,
                'price': tier_config[tier_name]['price'],
                'avg_quality': tier_farmers['Overall_Credit_Quality_Score'].mean(),
                'min_quality_threshold': tier_config[tier_name]['min_quality']
            }
        else:
            tier_stats[tier_name] = {
                'num_sellers': 0,
                'credits': 0.0,
                'cost': 0.0,
                'price': tier_config[tier_name]['price'],
                'avg_quality': 0.0,
                'min_quality_threshold': tier_config[tier_name]['min_quality']
            }
    
    # Overall quality weighted by credits
    quality_weighted_avg = np.average(
        participants['Overall_Credit_Quality_Score'].values,
        weights=participants['Potential_Carbon_Credits_tCO2e'].values
    )
    
    return {
        'mechanism_name': 'Quality-Tiered Auction',
        'success': True,
        'winners_by_tier': winners,
        'payments': payments,
        'total_cost': total_cost,
        'credits_purchased': total_credits,
        'num_sellers': len(participants),
        'tier_statistics': tier_stats,
        'avg_quality': quality_weighted_avg,
        'quality_weighted_avg_price': total_cost / total_credits if total_credits > 0 else 0,
        'budget_used': total_cost,
        'budget_utilization': total_cost / budget_max if budget_max else None,
        'participation_rate': len(participants) / len(data)
    }


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("QUALITY-TIERED BUYER MECHANISM")
    print("=" * 70)
    
    # Create example data
    np.random.seed(42)
    n_farmers = 100
    
    example_data = pd.DataFrame({
        'Farmer_ID': [f'F_{i:03d}' for i in range(1, n_farmers + 1)],
        'b_i_Bid_Price_INR_per_tCO2e': np.random.uniform(1500, 4000, n_farmers),
        'Potential_Carbon_Credits_tCO2e': np.random.uniform(20, 150, n_farmers),
        'Overall_Credit_Quality_Score': np.random.uniform(0.2, 0.95, n_farmers)
    })
    
    print(f"\nExample data: {n_farmers} farmers")
    print(f"Quality range: {example_data['Overall_Credit_Quality_Score'].min():.2f} - "
          f"{example_data['Overall_Credit_Quality_Score'].max():.2f}")
    
    # Define tier configuration
    tier_config = {
        'Premium': {'price': 3500, 'min_quality': 0.75},
        'Standard': {'price': 2500, 'min_quality': 0.50},
        'Basic': {'price': 1500, 'min_quality': 0.25}
    }
    
    print("\nTier Configuration:")
    for tier_name, config in tier_config.items():
        print(f"  {tier_name}: ₹{config['price']}/tCO₂e (min quality: {config['min_quality']})")
    
    # Run mechanism
    print("\n" + "-" * 70)
    print("Running Quality-Tiered Auction")
    print("-" * 70)
    
    result = run_quality_tiered_auction(
        example_data,
        tier_config=tier_config
    )
    
    if result['success']:
        print(f"\n✓ Total credits purchased: {result['credits_purchased']:.2f} tCO₂e")
        print(f"✓ Total cost: ₹{result['total_cost']:,.2f}")
        print(f"✓ Average price: ₹{result['quality_weighted_avg_price']:.2f}/tCO₂e")
        print(f"✓ Average quality: {result['avg_quality']:.2f}")
        print(f"✓ Farmers participated: {result['num_sellers']}/{len(example_data)}")
        
        print("\nTier Breakdown:")
        for tier_name, stats in result['tier_statistics'].items():
            if stats['num_sellers'] > 0:
                print(f"\n  {tier_name}:")
                print(f"    Farmers: {stats['num_sellers']}")
                print(f"    Credits: {stats['credits']:.2f} tCO₂e")
                print(f"    Cost: ₹{stats['cost']:,.2f}")
                print(f"    Price: ₹{stats['price']:.2f}/tCO₂e")
                print(f"    Avg Quality: {stats['avg_quality']:.2f}")
    
    # Run with budget constraint
    print("\n" + "-" * 70)
    print("Running with Budget Constraint")
    print("-" * 70)
    
    result2 = run_quality_tiered_auction(
        example_data,
        tier_config=tier_config,
        budget_max=500000
    )
    
    if result2['success']:
        print(f"\n✓ Budget: ₹{500000:,.0f}")
        print(f"✓ Budget utilization: {result2['budget_utilization']:.1%}")
        print(f"✓ Credits purchased: {result2['credits_purchased']:.2f} tCO₂e")
        print(f"✓ Average quality: {result2['avg_quality']:.2f}")
        print(f"✓ Farmers participated: {result2['num_sellers']}")
    
    print("\n" + "=" * 70)
