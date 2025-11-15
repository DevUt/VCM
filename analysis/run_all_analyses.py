"""
Run All Mechanism Analyses
===========================

Comprehensive analysis of all VCM mechanisms with separate plots.

Mechanisms analyzed:
- b00: Baseline
- b01: Quality Tiered
- b02: Portfolio Optimizer
- b03a: Posted-Price VCG
- b03b: SBBA
- b04: Ausubel (if working)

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
from mechanisms.b01_quality_tiered import run_quality_tiered_auction
from mechanisms.b02_portfolio_optimizer import run_portfolio_optimization_auction
from mechanisms.b03_posted_price_vcg_a import run_posted_price_vcg
from mechanisms.b03_sbba_b import run_sbba_mechanism

# Set style
sns.set_style("whitegrid")
sns.set_palette("husl")
plt.rcParams['figure.dpi'] = 150

def save_plot(fig, filename, plot_dir):
    """Save plot and close figure."""
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, filename), dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  ✓ Saved: {filename}")

def analyze_baseline(df, results_dir, plot_dir):
    """Analyze baseline mechanism."""
    print("\n" + "=" * 80)
    print("ANALYZING: BASELINE MECHANISM")
    print("=" * 80)
    
    prices = [2500, 3000, 3500]
    budgets = [None, 500000, 800000]
    results = []
    
    for price in prices:
        for budget in budgets:
            result = run_baseline_flat_posted_price(df, posted_price=price, budget_max=budget)
            if result['success']:
                results.append({
                    'price': price,
                    'budget': 'Unlimited' if budget is None else budget,
                    'budget_val': budget if budget else 2000000,
                    'credits': result['credits_purchased'],
                    'cost': result['total_cost'],
                    'farmers': result['num_sellers'],
                    'participation': result['participation_rate']
                })
    
    results_df = pd.DataFrame(results)
    results_df.to_csv(os.path.join(results_dir, 'b00_baseline_results.csv'), index=False)
    
    # Plot 1: Credits vs Price
    fig, ax = plt.subplots(figsize=(10, 6))
    for budget in results_df['budget'].unique():
        subset = results_df[results_df['budget'] == budget]
        ax.plot(subset['price'], subset['credits'], marker='o', label=f'Budget: {budget}', linewidth=2, markersize=8)
    ax.set_xlabel('Posted Price (INR/tCO2e)', fontsize=11)
    ax.set_ylabel('Credits Purchased (tCO2e)', fontsize=11)
    ax.set_title('Baseline: Credits vs Price', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    save_plot(fig, 'b00_credits_vs_price.png', plot_dir)
    
    # Plot 2: Participation vs Price
    fig, ax = plt.subplots(figsize=(10, 6))
    for budget in results_df['budget'].unique():
        subset = results_df[results_df['budget'] == budget]
        ax.plot(subset['price'], subset['participation'] * 100, marker='s', label=f'Budget: {budget}', linewidth=2, markersize=8)
    ax.set_xlabel('Posted Price (INR/tCO2e)', fontsize=11)
    ax.set_ylabel('Participation Rate (%)', fontsize=11)
    ax.set_title('Baseline: Participation vs Price', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    save_plot(fig, 'b00_participation_vs_price.png', plot_dir)
    
    print(f"  Tested: {len(results_df)} scenarios")
    print(f"  Avg credits: {results_df['credits'].mean():.2f} tCO2e")
    print(f"  Avg participation: {results_df['participation'].mean():.1%}")
    
    return results_df

def analyze_quality_tiered(df, results_dir, plot_dir):
    """Analyze quality tiered mechanism."""
    print("\n" + "=" * 80)
    print("ANALYZING: QUALITY TIERED MECHANISM")
    print("=" * 80)
    
    # Test tier configurations
    tier_configs = [
        {'name': 'Default', 'Premium': 3500, 'Standard': 2500, 'Basic': 1800, 'p_thresh': 0.75, 's_thresh': 0.55},
        {'name': 'Wide Spread', 'Premium': 4500, 'Standard': 2500, 'Basic': 1500, 'p_thresh': 0.75, 's_thresh': 0.55},
        {'name': 'Narrow Spread', 'Premium': 3200, 'Standard': 2800, 'Basic': 2400, 'p_thresh': 0.75, 's_thresh': 0.55},
        {'name': 'Strict Quality', 'Premium': 3500, 'Standard': 2500, 'Basic': 1800, 'p_thresh': 0.80, 's_thresh': 0.65},
        {'name': 'Relaxed Quality', 'Premium': 3500, 'Standard': 2500, 'Basic': 1800, 'p_thresh': 0.70, 's_thresh': 0.50},
    ]
    
    results = []
    for config in tier_configs:
        tier_setup = {
            'Premium': {'price': config['Premium'], 'min_quality': config['p_thresh']},
            'Standard': {'price': config['Standard'], 'min_quality': config['s_thresh']},
            'Basic': {'price': config['Basic'], 'min_quality': 0.0}
        }
        
        result = run_quality_tiered_auction(df, tier_setup)
        if result['success']:
            tier_stats = result['tier_statistics']
            results.append({
                'config': config['name'],
                'credits': result['credits_purchased'],
                'cost': result['total_cost'],
                'quality': result['avg_quality'],
                'farmers': result['num_sellers'],
                'premium_credits': tier_stats['Premium']['credits'],
                'standard_credits': tier_stats['Standard']['credits'],
                'basic_credits': tier_stats['Basic']['credits'],
                'participation': result['participation_rate']
            })
    
    results_df = pd.DataFrame(results)
    results_df.to_csv(os.path.join(results_dir, 'b01_quality_tiered_results.csv'), index=False)
    
    # Plot 1: Credits by config
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(range(len(results_df)), results_df['credits'], color='#3498db', alpha=0.8)
    ax.set_xticks(range(len(results_df)))
    ax.set_xticklabels(results_df['config'], rotation=15, ha='right')
    ax.set_ylabel('Credits Purchased (tCO2e)', fontsize=11)
    ax.set_title('Quality Tiered: Credits by Configuration', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    save_plot(fig, 'b01_credits_by_config.png', plot_dir)
    
    # Plot 2: Quality by config
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(range(len(results_df)), results_df['quality'], color='#2ecc71', alpha=0.8)
    ax.set_xticks(range(len(results_df)))
    ax.set_xticklabels(results_df['config'], rotation=15, ha='right')
    ax.set_ylabel('Average Quality Score', fontsize=11)
    ax.set_title('Quality Tiered: Quality by Configuration', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    save_plot(fig, 'b01_quality_by_config.png', plot_dir)
    
    # Plot 3: Tier distribution (makes sense to merge)
    fig, ax = plt.subplots(figsize=(10, 6))
    tier_data = results_df[['config', 'premium_credits', 'standard_credits', 'basic_credits']].set_index('config')
    tier_data.plot(kind='bar', stacked=True, ax=ax, color=['#2ecc71', '#3498db', '#e74c3c'], alpha=0.8)
    ax.set_ylabel('Credits (tCO2e)', fontsize=11)
    ax.set_title('Quality Tiered: Credits by Tier', fontsize=12, fontweight='bold')
    ax.legend(['Premium', 'Standard', 'Basic'])
    ax.set_xticklabels(ax.get_xticklabels(), rotation=15, ha='right')
    ax.grid(True, alpha=0.3, axis='y')
    save_plot(fig, 'b01_tier_distribution.png', plot_dir)
    
    print(f"  Tested: {len(results_df)} configurations")
    print(f"  Avg quality: {results_df['quality'].mean():.3f}")
    
    return results_df

def analyze_portfolio(df, results_dir, plot_dir):
    """Analyze portfolio optimizer."""
    print("\n" + "=" * 80)
    print("ANALYZING: PORTFOLIO OPTIMIZER MECHANISM")
    print("=" * 80)
    
    weight_configs = [
        {'name': 'Balanced', 'credits': 0.4, 'quality': 0.3, 'cost': 0.3},
        {'name': 'Credit-Focused', 'credits': 0.6, 'quality': 0.2, 'cost': 0.2},
        {'name': 'Quality-Focused', 'credits': 0.2, 'quality': 0.6, 'cost': 0.2},
    ]
    
    results = []
    for wconfig in weight_configs:
        weights = {k: v for k, v in wconfig.items() if k != 'name'}
        result = run_portfolio_optimization_auction(
            df, budget_max=800000, target_credits=200, min_quality=0.6,
            diversity_constraints={'min_states': 3}, weights=weights
        )
        if result['success']:
            results.append({
                'config': wconfig['name'],
                'credits': result['credits_purchased'],
                'cost': result['total_cost'],
                'quality': result['diversity_metrics']['avg_quality'],
                'farmers': result['num_sellers'],
                'states': result['diversity_metrics']['num_states'],
                'practices': result['diversity_metrics']['num_practices'],
                'cost_per_credit': result['total_cost'] / result['credits_purchased']
            })
    
    results_df = pd.DataFrame(results)
    results_df.to_csv(os.path.join(results_dir, 'b02_portfolio_results.csv'), index=False)
    
    # Plot: Performance by weight config
    fig, ax = plt.subplots(figsize=(10, 6))
    x = np.arange(len(results_df))
    width = 0.25
    ax.bar(x - width, results_df['credits'] / results_df['credits'].max() * 100, width, label='Credits (norm)', alpha=0.8)
    ax.bar(x, results_df['quality'] / results_df['quality'].max() * 100, width, label='Quality (norm)', alpha=0.8)
    ax.bar(x + width, (1 - results_df['cost_per_credit'] / results_df['cost_per_credit'].max()) * 100, width, label='Efficiency (norm)', alpha=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(results_df['config'])
    ax.set_ylabel('Normalized Score (%)', fontsize=11)
    ax.set_title('Portfolio Optimizer: Performance by Weight Config', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    save_plot(fig, 'b02_performance_comparison.png', plot_dir)
    
    print(f"  Tested: {len(results_df)} weight configurations")
    print(f"  Avg diversity: {results_df['states'].mean():.1f} states, {results_df['practices'].mean():.1f} practices")
    
    return results_df

def analyze_posted_vcg(df, results_dir, plot_dir):
    """Analyze posted-price VCG."""
    print("\n" + "=" * 80)
    print("ANALYZING: POSTED-PRICE VCG MECHANISM")
    print("=" * 80)
    
    prices = [2200, 2700, 3200, 3700]
    budgets = [400000, 600000, 800000]
    quality_thresholds = [0.5, 0.65, 0.75]
    
    results = []
    for price in prices:
        for budget in budgets:
            for quality in quality_thresholds:
                result = run_posted_price_vcg(df, posted_price=price, budget_max=budget, min_quality=quality)
                if result['success']:
                    results.append({
                        'price': price,
                        'budget': budget,
                        'quality': quality,
                        'credits': result['credits_purchased'],
                        'cost': result['total_cost'],
                        'farmers': result['num_sellers'],
                        'farmer_surplus': result['total_farmer_surplus'],
                        'participation': result['participation_rate']
                    })
    
    results_df = pd.DataFrame(results)
    results_df.to_csv(os.path.join(results_dir, 'b03a_posted_vcg_results.csv'), index=False)
    
    # Plot 1: Credits vs Price (by quality)
    fig, ax = plt.subplots(figsize=(10, 6))
    for quality in sorted(results_df['quality'].unique()):
        subset = results_df[results_df['quality'] == quality].groupby('price')['credits'].mean()
        ax.plot(subset.index, subset.values, marker='o', label=f'Quality ≥{quality}', linewidth=2, markersize=8)
    ax.set_xlabel('Posted Price (INR/tCO2e)', fontsize=11)
    ax.set_ylabel('Avg Credits Purchased (tCO2e)', fontsize=11)
    ax.set_title('Posted-Price VCG: Credits vs Price by Quality', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    save_plot(fig, 'b03a_credits_vs_price_by_quality.png', plot_dir)
    
    # Plot 2: Farmer surplus
    fig, ax = plt.subplots(figsize=(10, 6))
    surplus_by_price = results_df.groupby('price')['farmer_surplus'].mean()
    ax.bar(range(len(surplus_by_price)), surplus_by_price.values, color='#2ecc71', alpha=0.8)
    ax.set_xticks(range(len(surplus_by_price)))
    ax.set_xticklabels(surplus_by_price.index)
    ax.set_ylabel('Avg Farmer Surplus (INR)', fontsize=11)
    ax.set_title('Posted-Price VCG: Farmer Surplus by Price', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    save_plot(fig, 'b03a_farmer_surplus.png', plot_dir)
    
    print(f"  Tested: {len(results_df)} scenarios")
    print(f"  Avg farmer surplus: ₹{results_df['farmer_surplus'].mean():,.0f}")
    
    return results_df

def analyze_sbba(df, results_dir, plot_dir):
    """Analyze SBBA."""
    print("\n" + "=" * 80)
    print("ANALYZING: SBBA MECHANISM")
    print("=" * 80)
    
    valuations = [3000, 3500, 4000, 4500]
    targets = [150, 200, 250]
    
    results = []
    for valuation in valuations:
        for target in targets:
            result = run_sbba_mechanism(df, buyer_valuation=valuation, target_credits=target, min_quality=0.6)
            if result['success']:
                results.append({
                    'valuation': valuation,
                    'target': target,
                    'clearing_price': result['clearing_price'],
                    'credits': result['credits_purchased'],
                    'cost': result['total_cost'],
                    'farmers': result['num_sellers'],
                    'buyer_surplus': result['buyer_surplus'],
                    'seller_surplus': result['seller_surplus'],
                    'surplus_split': result['surplus_split_buyer'],
                    'fair_split': result['properties']['fair_split']
                })
    
    results_df = pd.DataFrame(results)
    results_df.to_csv(os.path.join(results_dir, 'b03b_sbba_results.csv'), index=False)
    
    # Plot 1: Clearing price vs valuation
    fig, ax = plt.subplots(figsize=(10, 6))
    for target in sorted(results_df['target'].unique()):
        subset = results_df[results_df['target'] == target].groupby('valuation')['clearing_price'].mean()
        ax.plot(subset.index, subset.values, marker='o', label=f'Target: {target} tCO2e', linewidth=2, markersize=8)
    ax.plot([3000, 4500], [3000, 4500], 'k--', alpha=0.3, label='Valuation = Price')
    ax.set_xlabel('Buyer Valuation (INR/tCO2e)', fontsize=11)
    ax.set_ylabel('Clearing Price (INR/tCO2e)', fontsize=11)
    ax.set_title('SBBA: Clearing Price vs Valuation', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    save_plot(fig, 'b03b_clearing_price_dynamics.png', plot_dir)
    
    # Plot 2: Surplus split
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(results_df['buyer_surplus'], results_df['seller_surplus'], s=100, alpha=0.6, c=results_df['valuation'], cmap='viridis')
    max_surplus = max(results_df['buyer_surplus'].max(), results_df['seller_surplus'].max())
    ax.plot([0, max_surplus], [0, max_surplus], 'r--', alpha=0.5, label='50-50 Split')
    ax.set_xlabel('Buyer Surplus (INR)', fontsize=11)
    ax.set_ylabel('Seller Surplus (INR)', fontsize=11)
    ax.set_title('SBBA: Surplus Distribution', fontsize=12, fontweight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    cbar = plt.colorbar(ax.collections[0], ax=ax)
    cbar.set_label('Buyer Valuation (INR/tCO2e)')
    save_plot(fig, 'b03b_surplus_fairness.png', plot_dir)
    
    print(f"  Tested: {len(results_df)} scenarios")
    print(f"  Avg surplus split (buyer): {results_df['surplus_split'].mean():.1%}")
    print(f"  Fair split achieved: {results_df['fair_split'].sum() / len(results_df) * 100:.1f}%")
    
    return results_df

def run_all():
    """Run all analyses."""
    print("=" * 80)
    print("COMPREHENSIVE VCM MECHANISM ANALYSIS")
    print("=" * 80)
    
    # Load data
    data_path = os.path.join(os.path.dirname(__file__), '../data/vcm/vcm_farmers_complete.csv')
    df = pd.read_csv(data_path)
    print(f"\nLoaded: {len(df)} farmers, {df['Potential_Carbon_Credits_tCO2e'].sum():.2f} tCO2e total")
    
    # Setup directories
    results_dir = os.path.join(os.path.dirname(__file__), '../results')
    plot_dir = os.path.join(results_dir, 'plots')
    
    # Run analyses
    b00 = analyze_baseline(df, results_dir, plot_dir)
    b01 = analyze_quality_tiered(df, results_dir, plot_dir)
    b02 = analyze_portfolio(df, results_dir, plot_dir)
    b03a = analyze_posted_vcg(df, results_dir, plot_dir)
    b03b = analyze_sbba(df, results_dir, plot_dir)
    
    # Create summary
    print("\n" + "=" * 80)
    print("FINAL SUMMARY")
    print("=" * 80)
    
    summary = pd.DataFrame({
        'Mechanism': ['Baseline', 'Quality-Tiered', 'Portfolio', 'Posted-VCG', 'SBBA'],
        'Avg_Credits': [b00['credits'].mean(), b01['credits'].mean(), b02['credits'].mean(), b03a['credits'].mean(), b03b['credits'].mean()],
        'Max_Credits': [b00['credits'].max(), b01['credits'].max(), b02['credits'].max(), b03a['credits'].max(), b03b['credits'].max()],
        'Avg_Cost': [b00['cost'].mean(), b01['cost'].mean(), b02['cost'].mean(), b03a['cost'].mean(), b03b['cost'].mean()],
        'Avg_Farmers': [b00['farmers'].mean(), b01['farmers'].mean(), b02['farmers'].mean(), b03a['farmers'].mean(), b03b['farmers'].mean()]
    })
    
    summary.to_csv(os.path.join(results_dir, 'mechanism_summary.csv'), index=False)
    print("\n" + summary.to_string(index=False))
    
    print("\n" + "=" * 80)
    print("✓ ALL ANALYSES COMPLETE")
    print(f"✓ Results saved to: {results_dir}")
    print(f"✓ Plots saved to: {plot_dir}")
    print("=" * 80)
    
    return summary

if __name__ == "__main__":
    summary = run_all()

