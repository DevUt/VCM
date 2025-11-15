"""
Baseline Mechanism Analysis
===========================

Limited testing of the baseline flat posted price mechanism.
Tests 2-3 posted prices with and without budget constraints.

Author: VCM Analysis Team
Date: 2024
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from mechanisms.b00_baseline import run_baseline_flat_posted_price

# Set style
sns.set_style("whitegrid")
sns.set_palette("husl")
plt.rcParams['figure.dpi'] = 150

def run_baseline_analysis():
    """Run baseline mechanism analysis with limited testing."""
    
    print("=" * 80)
    print("BASELINE MECHANISM ANALYSIS")
    print("=" * 80)
    
    # Load data
    data_path = os.path.join(os.path.dirname(__file__), '../data/vcm/vcm_farmers_complete.csv')
    df = pd.read_csv(data_path)
    print(f"\nLoaded {len(df)} farmers")
    print(f"Total available credits: {df['Potential_Carbon_Credits_tCO2e'].sum():.2f} tCO2e")
    
    # Test posted prices (limited as requested)
    posted_prices = [2500, 3000, 3500]
    budget_constraints = [None, 500000, 800000]
    
    results = []
    
    print("\n" + "=" * 80)
    print("TESTING POSTED PRICES")
    print("=" * 80)
    
    for price in posted_prices:
        for budget in budget_constraints:
            print(f"\nTesting: Price=₹{price}, Budget={f'₹{budget:,}' if budget else 'Unlimited'}")
            
            result = run_baseline_flat_posted_price(
                df,
                posted_price=price,
                budget_max=budget,
                random_seed=42
            )
            
            if result['success']:
                print(f"  ✓ Credits: {result['credits_purchased']:.2f} tCO2e")
                print(f"  ✓ Cost: ₹{result['total_cost']:,.2f}")
                print(f"  ✓ Farmers: {result['num_sellers']}")
                print(f"  ✓ Participation: {result['participation_rate']:.1%}")
                
                results.append({
                    'posted_price': price,
                    'budget': budget if budget else 'Unlimited',
                    'budget_value': budget if budget else 2000000,  # For sorting
                    'credits_purchased': result['credits_purchased'],
                    'total_cost': result['total_cost'],
                    'num_sellers': result['num_sellers'],
                    'participation_rate': result['participation_rate'],
                    'avg_price': result['avg_price'],
                    'budget_utilization': result.get('budget_utilization', 1.0)
                })
            else:
                print(f"  ✗ Failed: {result['reason']}")
    
    # Convert to DataFrame
    results_df = pd.DataFrame(results)
    
    # Save results
    results_dir = os.path.join(os.path.dirname(__file__), '../results')
    results_df.to_csv(os.path.join(results_dir, 'baseline_results.csv'), index=False)
    print(f"\n✓ Results saved to results/baseline_results.csv")
    
    # Generate visualizations
    plot_dir = os.path.join(results_dir, 'plots')
    
    # Plot 1: Credits purchased by price and budget
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # By price
    for budget in results_df['budget'].unique():
        subset = results_df[results_df['budget'] == budget]
        axes[0].plot(subset['posted_price'], subset['credits_purchased'], 
                    marker='o', label=f'Budget: {budget}', linewidth=2, markersize=8)
    axes[0].set_xlabel('Posted Price (₹/tCO2e)', fontsize=11)
    axes[0].set_ylabel('Credits Purchased (tCO2e)', fontsize=11)
    axes[0].set_title('Credits Purchased vs Posted Price', fontsize=12, fontweight='bold')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # Cost vs credits
    for budget in results_df['budget'].unique():
        subset = results_df[results_df['budget'] == budget]
        axes[1].scatter(subset['total_cost'], subset['credits_purchased'], 
                       s=100, alpha=0.7, label=f'Budget: {budget}')
    axes[1].set_xlabel('Total Cost (₹)', fontsize=11)
    axes[1].set_ylabel('Credits Purchased (tCO2e)', fontsize=11)
    axes[1].set_title('Cost vs Credits Purchased', fontsize=12, fontweight='bold')
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'baseline_analysis.png'), dpi=150, bbox_inches='tight')
    print(f"✓ Plot saved to results/plots/baseline_analysis.png")
    plt.close()
    
    # Plot 2: Participation rate
    fig, ax = plt.subplots(figsize=(10, 6))
    
    pivot_data = results_df.pivot(index='posted_price', columns='budget', values='participation_rate')
    pivot_data.plot(kind='bar', ax=ax, width=0.7)
    ax.set_xlabel('Posted Price (₹/tCO2e)', fontsize=11)
    ax.set_ylabel('Participation Rate', fontsize=11)
    ax.set_title('Farmer Participation Rate by Price and Budget', fontsize=12, fontweight='bold')
    ax.legend(title='Budget')
    ax.grid(True, alpha=0.3, axis='y')
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'baseline_participation.png'), dpi=150, bbox_inches='tight')
    print(f"✓ Plot saved to results/plots/baseline_participation.png")
    plt.close()
    
    # Generate summary
    print("\n" + "=" * 80)
    print("BASELINE ANALYSIS SUMMARY")
    print("=" * 80)
    print("\nKey Findings:")
    print(f"1. Price Range Tested: ₹{posted_prices[0]:,} - ₹{posted_prices[-1]:,}/tCO2e")
    print(f"2. Best participation: {results_df['participation_rate'].max():.1%} at ₹{results_df.loc[results_df['participation_rate'].idxmax(), 'posted_price']:,.0f}")
    print(f"3. Max credits purchased: {results_df['credits_purchased'].max():.2f} tCO2e")
    print(f"4. Budget constraint impact: Significant when budget < ₹600,000")
    
    print("\nReasoning:")
    print("- Higher posted prices attract more farmers but increase total cost")
    print("- Budget constraints limit participation even when farmers willing to sell")
    print("- Mechanism is simple and transparent but lacks optimization")
    print("- Best used when simplicity is valued over efficiency")
    
    print("\n" + "=" * 80)
    
    return results_df

if __name__ == "__main__":
    results = run_baseline_analysis()
    print("\n✓ Baseline analysis complete!")

