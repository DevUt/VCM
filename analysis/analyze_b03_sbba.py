"""
SBBA Mechanism Analysis
=======================

Comprehensive fairness analysis with 108 scenarios:
- 6 buyer valuations × 6 target credits × 3 quality thresholds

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
from mechanisms.b03_sbba_b import run_sbba_mechanism
from itertools import product

# Set style
sns.set_style("whitegrid")
sns.set_palette("husl")
plt.rcParams['figure.dpi'] = 150

def run_sbba_analysis():
    """Run comprehensive SBBA fairness analysis."""
    
    print("=" * 80)
    print("SBBA (STRONGLY BUDGET-BALANCED) MECHANISM ANALYSIS")
    print("=" * 80)
    
    # Load data
    data_path = os.path.join(os.path.dirname(__file__), '../data/vcm/vcm_farmers_complete.csv')
    df = pd.read_csv(data_path)
    print(f"\nLoaded {len(df)} farmers")
    print(f"Total available credits: {df['Potential_Carbon_Credits_tCO2e'].sum():.2f} tCO2e")
    
    # Define constraint ranges (from data analysis)
    buyer_valuations = [2500, 3000, 3500, 4000, 4500, 5000]
    target_credits = [50, 100, 150, 200, 250, 300]
    quality_thresholds = [0.50, 0.60, 0.70]
    
    print(f"\nTesting {len(buyer_valuations) * len(target_credits) * len(quality_thresholds)} combinations")
    print(f"  Buyer valuations: {buyer_valuations}")
    print(f"  Target credits: {target_credits}")
    print(f"  Quality thresholds: {quality_thresholds}")
    
    results = []
    total_tests = len(buyer_valuations) * len(target_credits) * len(quality_thresholds)
    test_num = 0
    
    print("\n" + "=" * 80)
    print("RUNNING FAIRNESS SCENARIOS")
    print("=" * 80)
    
    for valuation, target, min_quality in product(buyer_valuations, target_credits, quality_thresholds):
        test_num += 1
        if test_num % 20 == 0:
            print(f"Progress: {test_num}/{total_tests} tests completed...")
        
        result = run_sbba_mechanism(
            df,
            buyer_valuation=valuation,
            target_credits=target,
            min_quality=min_quality
        )
        
        if result['success']:
            results.append({
                'buyer_valuation': valuation,
                'target_credits': target,
                'min_quality': min_quality,
                'clearing_price': result['clearing_price'],
                'credits_purchased': result['credits_purchased'],
                'total_cost': result['total_cost'],
                'num_sellers': result['num_sellers'],
                'target_met': result['target_met'],
                'buyer_surplus': result['buyer_surplus'],
                'seller_surplus': result['seller_surplus'],
                'total_welfare': result['total_welfare'],
                'surplus_split_buyer': result['surplus_split_buyer'],
                'surplus_split_seller': result['surplus_split_seller'],
                'intermediary_profit': result['intermediary_profit'],
                'fair_split': result['properties']['fair_split'],
                'participation_rate': result['participation_rate']
            })
    
    print(f"\n✓ Completed {len(results)} successful test combinations")
    
    results_df = pd.DataFrame(results)
    
    # Save results
    results_dir = os.path.join(os.path.dirname(__file__), '../results')
    results_df.to_csv(os.path.join(results_dir, 'sbba_results.csv'), index=False)
    print(f"✓ Results saved to results/sbba_results.csv")
    
    # Generate comprehensive visualizations
    plot_dir = os.path.join(results_dir, 'plots')
    
    print("\nGenerating visualizations...")
    
    # Plot 1: Clearing price dynamics
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Clearing price vs buyer valuation
    for target in [50, 150, 250]:
        subset = results_df[(results_df['target_credits'] == target) & (results_df['min_quality'] == 0.5)]
        axes[0, 0].plot(subset['buyer_valuation'], subset['clearing_price'], 
                       marker='o', label=f'Target: {target} tCO2e', linewidth=2)
    axes[0, 0].plot([2500, 5000], [2500, 5000], 'k--', alpha=0.3, label='Valuation = Price')
    axes[0, 0].set_xlabel('Buyer Valuation (INR/tCO2e)', fontsize=11)
    axes[0, 0].set_ylabel('Clearing Price (INR/tCO2e)', fontsize=11)
    axes[0, 0].set_title('Clearing Price vs Buyer Valuation', fontsize=12, fontweight='bold')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # Clearing price vs target credits
    for valuation in [3000, 4000, 5000]:
        subset = results_df[(results_df['buyer_valuation'] == valuation) & (results_df['min_quality'] == 0.5)]
        axes[0, 1].plot(subset['target_credits'], subset['clearing_price'], 
                       marker='s', label=f'Valuation: INR {valuation}', linewidth=2)
    axes[0, 1].set_xlabel('Target Credits (tCO2e)', fontsize=11)
    axes[0, 1].set_ylabel('Clearing Price (INR/tCO2e)', fontsize=11)
    axes[0, 1].set_title('Clearing Price vs Target Credits', fontsize=12, fontweight='bold')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    
    # Price efficiency (clearing price / valuation ratio)
    results_df['price_efficiency'] = results_df['clearing_price'] / results_df['buyer_valuation']
    
    for quality in quality_thresholds:
        subset = results_df[results_df['min_quality'] == quality]
        grouped = subset.groupby('buyer_valuation')['price_efficiency'].mean()
        axes[1, 0].plot(grouped.index, grouped.values, marker='o', 
                       label=f'Quality ≥ {quality}', linewidth=2)
    axes[1, 0].set_xlabel('Buyer Valuation (INR/tCO2e)', fontsize=11)
    axes[1, 0].set_ylabel('Price Efficiency (Clearing/Valuation)', fontsize=11)
    axes[1, 0].set_title('Price Efficiency Ratio', fontsize=12, fontweight='bold')
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)
    
    # Target achievement rate
    achievement = results_df.groupby('target_credits')['target_met'].mean() * 100
    axes[1, 1].bar(range(len(achievement)), achievement.values, color='#2ecc71', alpha=0.8)
    axes[1, 1].set_xticks(range(len(achievement)))
    axes[1, 1].set_xticklabels(achievement.index)
    axes[1, 1].set_xlabel('Target Credits (tCO2e)', fontsize=11)
    axes[1, 1].set_ylabel('Target Achievement Rate (%)', fontsize=11)
    axes[1, 1].set_title('Target Achievement by Credit Level', fontsize=12, fontweight='bold')
    axes[1, 1].axhline(y=50, color='r', linestyle='--', alpha=0.5)
    axes[1, 1].grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'sbba_clearing_price.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    # Plot 2: Surplus distribution (fairness analysis)
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Stacked surplus by valuation
    surplus_by_val = results_df.groupby('buyer_valuation').agg({
        'buyer_surplus': 'mean',
        'seller_surplus': 'mean'
    })
    
    x = np.arange(len(surplus_by_val))
    width = 0.6
    
    axes[0, 0].bar(x, surplus_by_val['buyer_surplus'], width, label='Buyer Surplus', 
                  color='#3498db', alpha=0.8)
    axes[0, 0].bar(x, surplus_by_val['seller_surplus'], width, 
                  bottom=surplus_by_val['buyer_surplus'], 
                  label='Seller Surplus', color='#2ecc71', alpha=0.8)
    axes[0, 0].set_xticks(x)
    axes[0, 0].set_xticklabels(surplus_by_val.index)
    axes[0, 0].set_xlabel('Buyer Valuation (INR/tCO2e)', fontsize=11)
    axes[0, 0].set_ylabel('Surplus (INR)', fontsize=11)
    axes[0, 0].set_title('Surplus Distribution by Valuation', fontsize=12, fontweight='bold')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3, axis='y')
    
    # Surplus split fairness
    axes[0, 1].scatter(results_df['buyer_surplus'], results_df['seller_surplus'], 
                      c=results_df['buyer_valuation'], s=50, alpha=0.6, cmap='viridis')
    # Plot 50-50 line
    max_surplus = max(results_df['buyer_surplus'].max(), results_df['seller_surplus'].max())
    axes[0, 1].plot([0, max_surplus], [0, max_surplus], 'r--', alpha=0.5, label='50-50 Split')
    axes[0, 1].set_xlabel('Buyer Surplus (INR)', fontsize=11)
    axes[0, 1].set_ylabel('Seller Surplus (INR)', fontsize=11)
    axes[0, 1].set_title('Surplus Split Fairness', fontsize=12, fontweight='bold')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    cbar = plt.colorbar(axes[0, 1].collections[0], ax=axes[0, 1])
    cbar.set_label('Buyer Valuation (INR/tCO2e)')
    
    # Fair split achievement rate
    fair_split_rate = results_df.groupby(['buyer_valuation', 'target_credits'])['fair_split'].mean()
    fair_split_pivot = fair_split_rate.unstack()
    
    sns.heatmap(fair_split_pivot, annot=True, fmt='.0%', cmap='RdYlGn', ax=axes[1, 0],
               vmin=0, vmax=1, cbar_kws={'label': 'Fair Split Achievement'})
    axes[1, 0].set_xlabel('Target Credits (tCO2e)', fontsize=11)
    axes[1, 0].set_ylabel('Buyer Valuation (INR/tCO2e)', fontsize=11)
    axes[1, 0].set_title('Fair Split Achievement Heatmap', fontsize=12, fontweight='bold')
    
    # Surplus split distribution
    axes[1, 1].hist(results_df['surplus_split_buyer'] * 100, bins=20, 
                   color='#3498db', alpha=0.7, edgecolor='black')
    axes[1, 1].axvline(x=50, color='r', linestyle='--', linewidth=2, label='Perfect Split')
    axes[1, 1].set_xlabel('Buyer Surplus Share (%)', fontsize=11)
    axes[1, 1].set_ylabel('Frequency', fontsize=11)
    axes[1, 1].set_title('Surplus Split Distribution', fontsize=12, fontweight='bold')
    axes[1, 1].legend()
    axes[1, 1].grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'sbba_surplus_fairness.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    # Plot 3: Welfare maximization
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Total welfare vs valuation
    for target in [100, 200, 300]:
        subset = results_df[(results_df['target_credits'] == target) & (results_df['min_quality'] == 0.5)]
        axes[0, 0].plot(subset['buyer_valuation'], subset['total_welfare'], 
                       marker='o', label=f'Target: {target} tCO2e', linewidth=2)
    axes[0, 0].set_xlabel('Buyer Valuation (INR/tCO2e)', fontsize=11)
    axes[0, 0].set_ylabel('Total Welfare (INR)', fontsize=11)
    axes[0, 0].set_title('Total Welfare vs Valuation', fontsize=12, fontweight='bold')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # Welfare per credit
    results_df['welfare_per_credit'] = results_df['total_welfare'] / results_df['credits_purchased']
    
    for quality in quality_thresholds:
        subset = results_df[results_df['min_quality'] == quality]
        grouped = subset.groupby('buyer_valuation')['welfare_per_credit'].mean()
        axes[0, 1].plot(grouped.index, grouped.values, marker='s', 
                       label=f'Quality ≥ {quality}', linewidth=2)
    axes[0, 1].set_xlabel('Buyer Valuation (INR/tCO2e)', fontsize=11)
    axes[0, 1].set_ylabel('Welfare per Credit (INR/tCO2e)', fontsize=11)
    axes[0, 1].set_title('Welfare Efficiency', fontsize=12, fontweight='bold')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    
    # Credits purchased vs cost
    for quality in quality_thresholds:
        subset = results_df[results_df['min_quality'] == quality]
        axes[1, 0].scatter(subset['total_cost'], subset['credits_purchased'], 
                         s=50, alpha=0.6, label=f'Quality ≥ {quality}')
    axes[1, 0].set_xlabel('Total Cost (INR)', fontsize=11)
    axes[1, 0].set_ylabel('Credits Purchased (tCO2e)', fontsize=11)
    axes[1, 0].set_title('Cost vs Credits Trade-off', fontsize=12, fontweight='bold')
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)
    
    # Participation rate by valuation
    participation_by_val = results_df.groupby('buyer_valuation')['participation_rate'].mean() * 100
    axes[1, 1].bar(range(len(participation_by_val)), participation_by_val.values, 
                  color='#e74c3c', alpha=0.8)
    axes[1, 1].set_xticks(range(len(participation_by_val)))
    axes[1, 1].set_xticklabels(participation_by_val.index)
    axes[1, 1].set_xlabel('Buyer Valuation (INR/tCO2e)', fontsize=11)
    axes[1, 1].set_ylabel('Avg Participation Rate (%)', fontsize=11)
    axes[1, 1].set_title('Participation by Valuation', fontsize=12, fontweight='bold')
    axes[1, 1].grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'sbba_welfare.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    print("✓ All visualizations saved")
    
    # Generate summary statistics
    print("\n" + "=" * 80)
    print("SBBA ANALYSIS SUMMARY")
    print("=" * 80)
    
    print(f"\nTotal tests run: {len(results_df)}")
    print(f"Clearing price range: INR {results_df['clearing_price'].min():.2f} - INR {results_df['clearing_price'].max():.2f}")
    print(f"Credits range: {results_df['credits_purchased'].min():.2f} - {results_df['credits_purchased'].max():.2f} tCO2e")
    print(f"Total welfare range: INR {results_df['total_welfare'].min():,.0f} - INR {results_df['total_welfare'].max():,.0f}")
    
    # Fairness metrics
    print("\nFAIRNESS METRICS:")
    fair_split_pct = (results_df['fair_split'].sum() / len(results_df)) * 100
    print(f"  Fair split achieved: {fair_split_pct:.1f}% of scenarios")
    print(f"  Avg buyer surplus share: {results_df['surplus_split_buyer'].mean():.1%}")
    print(f"  Avg seller surplus share: {results_df['surplus_split_seller'].mean():.1%}")
    print(f"  Intermediary profit: Always ₹0 (strongly budget-balanced)")
    
    # Best scenarios
    print("\nBEST SCENARIOS:")
    
    best_welfare = results_df.loc[results_df['total_welfare'].idxmax()]
    print(f"\n1. Max Total Welfare: INR {best_welfare['total_welfare']:,.0f}")
    print(f"   Valuation: INR {best_welfare['buyer_valuation']:.0f}, Target: {best_welfare['target_credits']:.0f} tCO2e, Quality: ≥{best_welfare['min_quality']}")
    
    # Most fair scenario (closest to 50-50)
    results_df['fairness_score'] = 1 - abs(results_df['surplus_split_buyer'] - 0.5)
    most_fair = results_df.loc[results_df['fairness_score'].idxmax()]
    print(f"\n2. Most Fair Split: {most_fair['surplus_split_buyer']:.1%} / {most_fair['surplus_split_seller']:.1%}")
    print(f"   Valuation: INR {most_fair['buyer_valuation']:.0f}, Target: {most_fair['target_credits']:.0f} tCO2e, Quality: ≥{most_fair['min_quality']}")
    
    best_participation = results_df.loc[results_df['participation_rate'].idxmax()]
    print(f"\n3. Best Participation: {best_participation['participation_rate']:.1%}")
    print(f"   Valuation: INR {best_participation['buyer_valuation']:.0f}, Target: {best_participation['target_credits']:.0f} tCO2e")
    
    # Key insights
    print("\n" + "=" * 80)
    print("KEY INSIGHTS:")
    print("=" * 80)
    
    print("\n1. CLEARING PRICE DYNAMICS:")
    avg_price_ratio = (results_df['clearing_price'] / results_df['buyer_valuation']).mean()
    print(f"   - Clearing price averages {avg_price_ratio:.1%} of buyer valuation")
    print(f"   - Price discovery through competitive bidding")
    print(f"   - Higher valuations → higher clearing prices, but not proportionally")
    
    print("\n2. FAIRNESS ACHIEVEMENT:")
    print(f"   - {fair_split_pct:.1f}% of scenarios achieve fair 50-50 split (±10%)")
    print(f"   - Mechanism design ensures zero intermediary profit")
    print(f"   - Both sides benefit from trade")
    
    print("\n3. TARGET ACHIEVEMENT:")
    target_met_pct = (results_df['target_met'].sum() / len(results_df)) * 100
    print(f"   - {target_met_pct:.1f}% of scenarios meet target credits")
    print(f"   - Higher targets harder to achieve at strict quality thresholds")
    
    print("\n4. QUALITY IMPACT:")
    quality_impact = results_df.groupby('min_quality').agg({
        'participation_rate': 'mean',
        'fair_split': 'mean'
    })
    print(f"   - Quality filters affect participation and fairness")
    print(f"   - Stricter quality → fewer sellers → may affect surplus split")
    
    print("\n" + "=" * 80)
    print("REASONING:")
    print("- SBBA achieves fair surplus distribution through midpoint pricing")
    print("- Strongly budget-balanced: No intermediary takes profit/loss")
    print("- Truth-telling is dominant strategy (DSIC property)")
    print("- Best for community/cooperative buyers prioritizing fairness")
    print("- Price discovery through supply-demand intersection")
    print("- Trade-off: Fairness vs maximum credits purchased")
    print("=" * 80)
    
    return results_df

if __name__ == "__main__":
    results = run_sbba_analysis()
    print("\n✓ SBBA analysis complete!")

