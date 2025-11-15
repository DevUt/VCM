"""
Portfolio Optimizer Mechanism Analysis
======================================

Comprehensive analysis of multi-dimensional portfolio optimization.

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
from mechanisms.b02_portfolio_optimizer import run_portfolio_optimization_auction
from itertools import product

# Set style
sns.set_style("whitegrid")
sns.set_palette("husl")
plt.rcParams['figure.dpi'] = 150

def run_portfolio_analysis():
    """Run comprehensive portfolio optimizer analysis."""
    
    print("=" * 80)
    print("PORTFOLIO OPTIMIZER MECHANISM ANALYSIS")
    print("=" * 80)
    
    # Load data
    data_path = os.path.join(os.path.dirname(__file__), '../data/vcm/vcm_farmers_complete.csv')
    df = pd.read_csv(data_path)
    print(f"\nLoaded {len(df)} farmers")
    print(f"States: {df['State'].nunique()}, Practices: {df['Practice'].nunique()}")
    
    # Test configurations
    budgets = [400000, 600000, 800000, 1000000]
    targets = [150, 200, 250]
    
    # Weight configurations
    weight_configs = [
        {'name': 'Balanced', 'credits': 0.4, 'quality': 0.3, 'cost': 0.3},
        {'name': 'Credit-Focused', 'credits': 0.6, 'quality': 0.2, 'cost': 0.2},
        {'name': 'Quality-Focused', 'credits': 0.2, 'quality': 0.6, 'cost': 0.2},
        {'name': 'Cost-Focused', 'credits': 0.2, 'quality': 0.2, 'cost': 0.6},
    ]
    
    # Diversity constraints
    diversity_configs = [
        {'name': 'No Diversity', 'constraints': None},
        {'name': 'Min States', 'constraints': {'min_states': 3}},
        {'name': 'Min Practices', 'constraints': {'min_practices': 3}},
        {'name': 'Balanced Portfolio', 'constraints': {'min_states': 3, 'min_practices': 3, 'max_per_state': 0.4}},
    ]
    
    results = []
    test_num = 0
    
    print(f"\nTesting configurations...")
    
    for budget in budgets:
        for target in targets:
            for weight_config in weight_configs:
                for div_config in diversity_configs:
                    test_num += 1
                    
                    weights = {k: v for k, v in weight_config.items() if k != 'name'}
                    
                    result = run_portfolio_optimization_auction(
                        df,
                        budget_max=budget,
                        target_credits=target,
                        min_quality=0.6,
                        diversity_constraints=div_config['constraints'],
                        weights=weights
                    )
                    
                    if result['success']:
                        results.append({
                            'budget': budget,
                            'target': target,
                            'weight_config': weight_config['name'],
                            'diversity_config': div_config['name'],
                            'credits': result['credits_purchased'],
                            'cost': result['total_cost'],
                            'num_sellers': result['num_sellers'],
                            'avg_quality': result['avg_quality'],
                            'num_states': result['diversity_metrics']['num_states'],
                            'num_practices': result['diversity_metrics']['num_practices'],
                            'cost_per_credit': result['total_cost'] / result['credits_purchased'],
                            'budget_utilization': result['total_cost'] / budget,
                            'target_met': result['target_met']
                        })
    
    print(f"✓ Completed {len(results)} successful tests")
    
    results_df = pd.DataFrame(results)
    
    # Save results
    results_dir = os.path.join(os.path.dirname(__file__), '../results')
    results_df.to_csv(os.path.join(results_dir, 'portfolio_optimizer_results.csv'), index=False)
    
    # Generate SEPARATE plots
    plot_dir = os.path.join(results_dir, 'plots')
    
    # Plot 1: Credits by weight configuration
    fig, ax = plt.subplots(figsize=(10, 6))
    weight_credits = results_df.groupby('weight_config')['credits'].mean().sort_values(ascending=False)
    ax.bar(range(len(weight_credits)), weight_credits.values, color='#3498db', alpha=0.8)
    ax.set_xticks(range(len(weight_credits)))
    ax.set_xticklabels(weight_credits.index, rotation=0)
    ax.set_ylabel('Average Credits Purchased (tCO2e)', fontsize=11)
    ax.set_title('Portfolio Optimizer: Credits by Weight Configuration', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'b02_credits_by_weights.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    # Plot 2: Quality by weight configuration
    fig, ax = plt.subplots(figsize=(10, 6))
    weight_quality = results_df.groupby('weight_config')['avg_quality'].mean().sort_values(ascending=False)
    ax.bar(range(len(weight_quality)), weight_quality.values, color='#2ecc71', alpha=0.8)
    ax.set_xticks(range(len(weight_quality)))
    ax.set_xticklabels(weight_quality.index, rotation=0)
    ax.set_ylabel('Average Quality Score', fontsize=11)
    ax.set_title('Portfolio Optimizer: Quality by Weight Configuration', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'b02_quality_by_weights.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    # Plot 3: Cost efficiency by weight configuration
    fig, ax = plt.subplots(figsize=(10, 6))
    weight_cost = results_df.groupby('weight_config')['cost_per_credit'].mean().sort_values()
    ax.bar(range(len(weight_cost)), weight_cost.values, color='#e74c3c', alpha=0.8)
    ax.set_xticks(range(len(weight_cost)))
    ax.set_xticklabels(weight_cost.index, rotation=0)
    ax.set_ylabel('Cost per Credit (INR/tCO2e)', fontsize=11)
    ax.set_title('Portfolio Optimizer: Cost Efficiency by Weight Configuration', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'b02_cost_efficiency_by_weights.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    # Plot 4: Diversity impact
    fig, ax = plt.subplots(figsize=(10, 6))
    div_data = results_df.groupby('diversity_config').agg({
        'num_states': 'mean',
        'num_practices': 'mean'
    })
    x = np.arange(len(div_data))
    width = 0.35
    ax.bar(x - width/2, div_data['num_states'], width, label='States', alpha=0.8, color='#9b59b6')
    ax.bar(x + width/2, div_data['num_practices'], width, label='Practices', alpha=0.8, color='#f39c12')
    ax.set_xticks(x)
    ax.set_xticklabels(div_data.index, rotation=15, ha='right')
    ax.set_ylabel('Average Count', fontsize=11)
    ax.set_title('Portfolio Optimizer: Diversity Impact', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'b02_diversity_impact.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    # Plot 5: Budget utilization
    fig, ax = plt.subplots(figsize=(10, 6))
    budget_util = results_df.groupby('budget')['budget_utilization'].mean()
    ax.plot(budget_util.index / 1000, budget_util.values * 100, marker='o', linewidth=2, markersize=8, color='#16a085')
    ax.set_xlabel('Budget (₹ thousands)', fontsize=11)
    ax.set_ylabel('Budget Utilization (%)', fontsize=11)
    ax.set_title('Portfolio Optimizer: Budget Utilization', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'b02_budget_utilization.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    # Plot 6: Performance heatmap (only merged when it makes sense)
    fig, ax = plt.subplots(figsize=(10, 7))
    pivot = results_df.pivot_table(values='credits', index='weight_config', columns='diversity_config', aggfunc='mean')
    sns.heatmap(pivot, annot=True, fmt='.1f', cmap='YlGnBu', ax=ax, cbar_kws={'label': 'Credits (tCO2e)'})
    ax.set_title('Portfolio Optimizer: Credits by Configuration', fontsize=12, fontweight='bold')
    ax.set_xlabel('Diversity Configuration', fontsize=11)
    ax.set_ylabel('Weight Configuration', fontsize=11)
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'b02_performance_heatmap.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    print("✓ All plots saved as separate files")
    
    # Summary
    print("\n" + "=" * 80)
    print("PORTFOLIO OPTIMIZER SUMMARY")
    print("=" * 80)
    
    print(f"\nAverage Performance:")
    print(f"  Credits: {results_df['credits'].mean():.2f} tCO2e")
    print(f"  Quality: {results_df['avg_quality'].mean():.3f}")
    print(f"  Cost/Credit: ₹{results_df['cost_per_credit'].mean():.2f}")
    print(f"  States: {results_df['num_states'].mean():.1f}")
    print(f"  Practices: {results_df['num_practices'].mean():.1f}")
    
    print("\nBest Configurations:")
    best_credits = results_df.loc[results_df['credits'].idxmax()]
    print(f"  Max Credits: {best_credits['credits']:.2f} tCO2e")
    print(f"    Weights: {best_credits['weight_config']}, Diversity: {best_credits['diversity_config']}")
    
    best_quality = results_df.loc[results_df['avg_quality'].idxmax()]
    print(f"  Max Quality: {best_quality['avg_quality']:.3f}")
    print(f"    Weights: {best_quality['weight_config']}, Diversity: {best_quality['diversity_config']}")
    
    best_efficiency = results_df.loc[results_df['cost_per_credit'].idxmin()]
    print(f"  Best Efficiency: ₹{best_efficiency['cost_per_credit']:.2f}/tCO2e")
    print(f"    Weights: {best_efficiency['weight_config']}, Diversity: {best_efficiency['diversity_config']}")
    
    print("\n" + "=" * 80)
    print("REASONING:")
    print("- Credit-focused weights maximize volume")
    print("- Quality-focused weights improve average quality")
    print("- Cost-focused weights optimize efficiency")
    print("- Diversity constraints reduce concentration risk")
    print("- Portfolio optimization best for institutional buyers")
    print("=" * 80)
    
    return results_df

if __name__ == "__main__":
    results = run_portfolio_analysis()
    print("\n✓ Portfolio optimizer analysis complete!")

