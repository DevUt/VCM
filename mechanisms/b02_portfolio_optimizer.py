"""
Portfolio Optimizer Buyer Mechanism
====================================

Type 6: Multi-Dimensional Portfolio Optimization

This buyer optimizes multiple objectives simultaneously:
- Credit quantity
- Credit quality  
- Cost efficiency
- Portfolio diversity (geographic, practice, vintage)

Handles multiple constraints:
- Budget constraints
- Credit target constraints
- Quality requirements
- Diversity requirements (min states, practices, etc.)

Use Cases:
- Large institutional buyers (World Bank, climate funds)
- Buyers with ESG reporting requirements
- Portfolio managers seeking diversification
- Buyers with regulatory diversity requirements

Mechanism:
- Multi-objective optimization using weighted scoring
- Greedy approximation algorithm
- Full implementation would use integer programming (e.g., PuLP, Gurobi)

Properties:
- Handles complex constraint sets
- Balances multiple competing objectives
- Transparent weighting scheme
- Individual rationality maintained

Author: VCM Research Team
Date: 2024
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional, List


def run_portfolio_optimization_auction(
    data: pd.DataFrame,
    budget_max: float,
    target_credits: Optional[float] = None,
    min_quality: float = 0.0,
    diversity_constraints: Optional[Dict] = None,
    weights: Optional[Dict[str, float]] = None
) -> Dict:
    """
    Multi-dimensional portfolio optimization mechanism.
    
    Mechanism:
    1. Normalize each objective to [0,1] scale
    2. Compute composite score: weighted sum of normalized objectives
    3. Greedily select farmers by composite score
    4. Check diversity constraints before adding each farmer
    5. Stop when budget exhausted or constraints met
    
    Args:
        data: Farmer DataFrame with columns:
            - Farmer_ID
            - b_i_Bid_Price_INR_per_tCO2e
            - Potential_Carbon_Credits_tCO2e
            - Overall_Credit_Quality_Score
            - State (for geographic diversity)
            - Practice (for practice diversity)
            - Vintage_Year (optional)
        budget_max: Maximum budget
        target_credits: Target credits (optional)
        min_quality: Minimum quality threshold
        diversity_constraints: Dict with optional keys:
            - min_states: minimum number of states
            - min_practices: minimum number of practices
            - max_per_state: maximum credits from single state (%)
            - max_per_practice: maximum credits from single practice (%)
        weights: Objective weights (default: equal weighting)
            - credits: weight for credit quantity (default: 0.4)
            - quality: weight for quality (default: 0.3)
            - cost: weight for cost efficiency (default: 0.3)
    
    Returns:
        dict with:
            - mechanism_name: str
            - winners: list of Farmer_IDs
            - payments: dict {Farmer_ID: payment}
            - total_cost: float
            - credits_purchased: float
            - diversity_metrics: detailed diversity statistics
            - constraints_met: boolean checks for each constraint
    """
    
    # Default weights if not provided
    if weights is None:
        weights = {
            'credits': 0.4,
            'quality': 0.3,
            'cost': 0.3  # Higher weight = prefer lower cost
        }
    
    # Default diversity constraints
    if diversity_constraints is None:
        diversity_constraints = {}
    
    # Filter by minimum quality
    eligible = data[data.get('Overall_Credit_Quality_Score', 1.0) >= min_quality].copy()
    
    if len(eligible) == 0:
        return {
            'mechanism_name': 'Portfolio Optimization Auction',
            'success': False,
            'reason': f'No farmers meet minimum quality threshold {min_quality}',
            'winners': [],
            'payments': {},
            'total_cost': 0.0,
            'credits_purchased': 0.0,
            'diversity_metrics': {},
            'constraints_met': {}
        }
    
    # Normalize objectives to [0, 1]
    max_credits = eligible['Potential_Carbon_Credits_tCO2e'].max()
    max_cost = eligible['b_i_Bid_Price_INR_per_tCO2e'].max()
    
    eligible['credits_norm'] = eligible['Potential_Carbon_Credits_tCO2e'] / max_credits
    eligible['quality_norm'] = eligible['Overall_Credit_Quality_Score']
    # Cost: normalize inversely (lower cost = higher score)
    eligible['cost_norm'] = 1 - (eligible['b_i_Bid_Price_INR_per_tCO2e'] / max_cost)
    
    # Compute composite score
    eligible['composite_score'] = (
        weights['credits'] * eligible['credits_norm'] +
        weights['quality'] * eligible['quality_norm'] +
        weights['cost'] * eligible['cost_norm']
    )
    
    # Sort by composite score (descending - higher is better)
    eligible = eligible.sort_values('composite_score', ascending=False).reset_index(drop=True)
    
    # Greedy selection with constraint checking
    selected_farmers = []
    cumulative_cost = 0.0
    cumulative_credits = 0.0
    
    # Diversity tracking
    states_included = set()
    practices_included = set()
    state_credits = {}
    practice_credits = {}
    vintages_included = set()
    
    for idx, row in eligible.iterrows():
        farmer_id = row['Farmer_ID']
        credits = row['Potential_Carbon_Credits_tCO2e']
        cost_per_credit = row['b_i_Bid_Price_INR_per_tCO2e']
        total_cost = cost_per_credit * credits
        
        state = row.get('State', 'Unknown')
        practice = row.get('Practice', 'Unknown')
        vintage = row.get('Vintage_Year', None)
        
        # Check budget constraint
        if cumulative_cost + total_cost > budget_max:
            continue
        
        # Check state concentration constraint
        max_per_state_pct = diversity_constraints.get('max_per_state', 1.0)
        if target_credits:
            max_credits_per_state = target_credits * max_per_state_pct
            current_state_credits = state_credits.get(state, 0)
            if current_state_credits + credits > max_credits_per_state:
                continue
        
        # Check practice concentration constraint
        max_per_practice_pct = diversity_constraints.get('max_per_practice', 1.0)
        if target_credits:
            max_credits_per_practice = target_credits * max_per_practice_pct
            current_practice_credits = practice_credits.get(practice, 0)
            if current_practice_credits + credits > max_credits_per_practice:
                continue
        
        # Add farmer to portfolio
        selected_farmers.append(row)
        cumulative_cost += total_cost
        cumulative_credits += credits
        
        # Update diversity tracking
        states_included.add(state)
        practices_included.add(practice)
        state_credits[state] = state_credits.get(state, 0) + credits
        practice_credits[practice] = practice_credits.get(practice, 0) + credits
        if vintage is not None:
            vintages_included.add(vintage)
        
        # Check if all targets met
        targets_met = True
        if target_credits and cumulative_credits < target_credits:
            targets_met = False
        if diversity_constraints.get('min_states', 0) > len(states_included):
            targets_met = False
        if diversity_constraints.get('min_practices', 0) > len(practices_included):
            targets_met = False
        
        if targets_met:
            break
    
    if len(selected_farmers) == 0:
        return {
            'mechanism_name': 'Portfolio Optimization Auction',
            'success': False,
            'reason': 'No feasible farmers found within budget and constraints',
            'winners': [],
            'payments': {},
            'total_cost': 0.0,
            'credits_purchased': 0.0,
            'diversity_metrics': {},
            'constraints_met': {}
        }
    
    # Create results
    selected_df = pd.DataFrame(selected_farmers)
    winners = selected_df['Farmer_ID'].tolist()
    payments = {
        row['Farmer_ID']: row['b_i_Bid_Price_INR_per_tCO2e'] * row['Potential_Carbon_Credits_tCO2e']
        for idx, row in selected_df.iterrows()
    }
    
    # Diversity metrics
    diversity_metrics = {
        'num_states': len(states_included),
        'num_practices': len(practices_included),
        'num_vintages': len(vintages_included),
        'states': list(states_included),
        'practices': list(practices_included),
        'state_distribution': {
            state: {
                'credits': credits,
                'percentage': credits / cumulative_credits if cumulative_credits > 0 else 0
            }
            for state, credits in state_credits.items()
        },
        'practice_distribution': {
            practice: {
                'credits': credits,
                'percentage': credits / cumulative_credits if cumulative_credits > 0 else 0
            }
            for practice, credits in practice_credits.items()
        },
        'avg_quality': selected_df['Overall_Credit_Quality_Score'].mean(),
        'quality_std': selected_df['Overall_Credit_Quality_Score'].std()
    }
    
    # Check which constraints are met
    constraints_met = {
        'budget': cumulative_cost <= budget_max,
        'credits': cumulative_credits >= target_credits if target_credits else True,
        'min_states': len(states_included) >= diversity_constraints.get('min_states', 0),
        'min_practices': len(practices_included) >= diversity_constraints.get('min_practices', 0)
    }
    
    # Check concentration constraints
    if target_credits:
        max_state_pct = max(state_credits.values()) / cumulative_credits if cumulative_credits > 0 else 0
        max_practice_pct = max(practice_credits.values()) / cumulative_credits if cumulative_credits > 0 else 0
        constraints_met['max_per_state'] = max_state_pct <= diversity_constraints.get('max_per_state', 1.0)
        constraints_met['max_per_practice'] = max_practice_pct <= diversity_constraints.get('max_per_practice', 1.0)
    
    return {
        'mechanism_name': 'Portfolio Optimization Auction',
        'success': True,
        'winners': winners,
        'payments': payments,
        'total_cost': cumulative_cost,
        'credits_purchased': cumulative_credits,
        'num_sellers': len(winners),
        'avg_price': cumulative_cost / cumulative_credits if cumulative_credits > 0 else 0,
        'diversity_metrics': diversity_metrics,
        'constraints_met': constraints_met,
        'budget_utilization': cumulative_cost / budget_max,
        'target_achievement': cumulative_credits / target_credits if target_credits else None,
        'weights_used': weights
    }


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("PORTFOLIO OPTIMIZER BUYER MECHANISM")
    print("=" * 70)
    
    # Create example data with diversity dimensions
    np.random.seed(42)
    n_farmers = 150
    
    states = ['Maharashtra', 'Gujarat', 'Karnataka', 'Tamil Nadu', 'Rajasthan']
    practices = ['Biochar', 'Agroforestry', 'Conservation Tillage', 'Crop Residue']
    vintages = [2020, 2021, 2022, 2023, 2024]
    
    example_data = pd.DataFrame({
        'Farmer_ID': [f'F_{i:03d}' for i in range(1, n_farmers + 1)],
        'b_i_Bid_Price_INR_per_tCO2e': np.random.uniform(1500, 4000, n_farmers),
        'Potential_Carbon_Credits_tCO2e': np.random.uniform(20, 150, n_farmers),
        'Overall_Credit_Quality_Score': np.random.uniform(0.3, 0.95, n_farmers),
        'State': np.random.choice(states, n_farmers),
        'Practice': np.random.choice(practices, n_farmers),
        'Vintage_Year': np.random.choice(vintages, n_farmers)
    })
    
    print(f"\nExample data: {n_farmers} farmers")
    print(f"States: {', '.join(states)}")
    print(f"Practices: {', '.join(practices)}")
    
    # Define constraints
    diversity_constraints = {
        'min_states': 3,
        'min_practices': 2,
        'max_per_state': 0.40,  # No state > 40% of portfolio
        'max_per_practice': 0.50  # No practice > 50% of portfolio
    }
    
    weights = {
        'credits': 0.35,
        'quality': 0.40,
        'cost': 0.25
    }
    
    print("\n" + "-" * 70)
    print("Running Portfolio Optimization")
    print("-" * 70)
    print(f"Budget: ₹800,000")
    print(f"Target: 2,500 tCO₂e")
    print(f"Min Quality: 0.5")
    print(f"\nDiversity Constraints:")
    for key, value in diversity_constraints.items():
        print(f"  {key}: {value}")
    print(f"\nObjective Weights:")
    for key, value in weights.items():
        print(f"  {key}: {value}")
    
    result = run_portfolio_optimization_auction(
        example_data,
        budget_max=800000,
        target_credits=2500,
        min_quality=0.5,
        diversity_constraints=diversity_constraints,
        weights=weights
    )
    
    if result['success']:
        print(f"\n✓ Total cost: ₹{result['total_cost']:,.2f}")
        print(f"✓ Budget utilization: {result['budget_utilization']:.1%}")
        print(f"✓ Credits purchased: {result['credits_purchased']:.2f} tCO₂e")
        print(f"✓ Target achievement: {result['target_achievement']:.1%}")
        print(f"✓ Average price: ₹{result['avg_price']:.2f}/tCO₂e")
        print(f"✓ Farmers selected: {result['num_sellers']}")
        
        print(f"\nDiversity Metrics:")
        dm = result['diversity_metrics']
        print(f"  States: {dm['num_states']} ({', '.join(dm['states'])})")
        print(f"  Practices: {dm['num_practices']} ({', '.join(dm['practices'])})")
        print(f"  Vintages: {dm['num_vintages']}")
        print(f"  Average quality: {dm['avg_quality']:.2f}")
        
        print(f"\nState Distribution:")
        for state, info in sorted(dm['state_distribution'].items(), 
                                 key=lambda x: x[1]['credits'], reverse=True):
            print(f"  {state}: {info['credits']:.0f} tCO₂e ({info['percentage']:.1%})")
        
        print(f"\nPractice Distribution:")
        for practice, info in sorted(dm['practice_distribution'].items(),
                                    key=lambda x: x[1]['credits'], reverse=True):
            print(f"  {practice}: {info['credits']:.0f} tCO₂e ({info['percentage']:.1%})")
        
        print(f"\nConstraints Met:")
        for constraint, met in result['constraints_met'].items():
            status = "✓" if met else "✗"
            print(f"  {status} {constraint}")
    
    print("\n" + "=" * 70)
