"""
Posted-Price VCG Mechanism Analysis
====================================

Comprehensive constraint testing with 120 combinations:
- 6 posted prices × 5 budget constraints × 4 quality thresholds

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
from mpl_toolkits.mplot3d import Axes3D
from mechanisms.b03_posted_price_vcg_a import run_posted_price_vcg
from itertools import product

# Set style
sns.set_style("whitegrid")
sns.set_palette("husl")
plt.rcParams['figure.dpi'] = 150

def run_posted_price_vcg_analysis():
    """Run comprehensive posted-price VCG analysis."""
    
    print("=" * 80)
    print("POSTED-PRICE VCG MECHANISM ANALYSIS")
    print("=" * 80)
    
    # Load data
    data_path = os.path.join(os.path.dirname(__file__), '../data/vcm/vcm_farmers_complete.csv')
    df = pd.read_csv(data_path)
    print(f"\nLoaded {len(df)} farmers")
    print(f"Total available credits: {df['Potential_Carbon_Credits_tCO2e'].sum():.2f} tCO2e")
    
    # Define constraint ranges (from data analysis)
    posted_prices = [1800, 2200, 2700, 3200, 3700, 4200]
    budgets = [200000, 400000, 600000, 800000, 1000000]
    quality_thresholds = [0.50, 0.60, 0.70, 0.80]
    
    print(f"\nTesting {len(posted_prices) * len(budgets) * len(quality_thresholds)} combinations")
    print(f"  Posted prices: {posted_prices}")
    print(f"  Budgets: {budgets}")
    print(f"  Quality thresholds: {quality_thresholds}")
    
    results = []
    total_tests = len(posted_prices) * len(budgets) * len(quality_thresholds)
    test_num = 0
    
    print("\n" + "=" * 80)
    print("RUNNING CONSTRAINT COMBINATIONS")
    print("=" * 80)
    
    for price, budget, min_quality in product(posted_prices, budgets, quality_thresholds):
        test_num += 1
        if test_num % 20 == 0:
            print(f"Progress: {test_num}/{total_tests} tests completed...")
        
        result = run_posted_price_vcg(
            df,
            posted_price=price,
            budget_max=budget,
            min_quality=min_quality
        )
        
        if result['success']:
            results.append({
                'posted_price': price,
                'budget': budget,
                'min_quality': min_quality,
                'credits_purchased': result['credits_purchased'],
                'total_cost': result['total_cost'],
                'num_sellers': result['num_sellers'],
                'avg_price': result['avg_price'],
                'participation_rate': result['participation_rate'],
                'total_farmer_surplus': result['total_farmer_surplus'],
                'avg_farmer_surplus': result['avg_farmer_surplus'],
                'budget_utilization': result.get('budget_utilization', 1.0),
                'cost_per_credit': result['total_cost'] / result['credits_purchased'] if result['credits_purchased'] > 0 else 0
            })
    
    print(f"\n✓ Completed {len(results)} successful test combinations")
    
    results_df = pd.DataFrame(results)
    
    # Save results
    results_dir = os.path.join(os.path.dirname(__file__), '../results')
    results_df.to_csv(os.path.join(results_dir, 'posted_price_vcg_results.csv'), index=False)
    print(f"✓ Results saved to results/posted_price_vcg_results.csv")
    
    # Generate comprehensive visualizations
    plot_dir = os.path.join(results_dir, 'plots')
    
    # Plot 1: 3D surface - Price × Budget → Credits
    print("\nGenerating visualizations...")
    
    fig = plt.figure(figsize=(15, 5))
    
    for i, quality in enumerate(quality_thresholds):
        ax = fig.add_subplot(1, 4, i+1, projection='3d')
        
        subset = results_df[results_df['min_quality'] == quality]
        
        # Create pivot for surface plot
        pivot = subset.pivot_table(values='credits_purchased', 
                                    index='posted_price', 
                                    columns='budget', 
                                    aggfunc='mean')
        
        X, Y = np.meshgrid(pivot.columns, pivot.index)
        Z = pivot.values
        
        surf = ax.plot_surface(X, Y, Z, cmap='viridis', alpha=0.8)
        ax.set_xlabel('Budget (INR)', fontsize=9)
        ax.set_ylabel('Price (INR/tCO2e)', fontsize=9)
        ax.set_zlabel('Credits (tCO2e)', fontsize=9)
        ax.set_title(f'Quality ≥ {quality}', fontsize=10, fontweight='bold')
        ax.view_init(elev=20, azim=45)
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'posted_price_3d_surfaces.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    # Plot 2: Heatmaps for each quality threshold
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    axes = axes.flatten()
    
    for i, quality in enumerate(quality_thresholds):
        subset = results_df[results_df['min_quality'] == quality]
        
        pivot = subset.pivot_table(values='credits_purchased', 
                                    index='posted_price', 
                                    columns='budget', 
                                    aggfunc='mean')
        
        sns.heatmap(pivot, annot=True, fmt='.0f', cmap='YlGnBu', ax=axes[i], 
                   cbar_kws={'label': 'Credits (tCO2e)'})
        axes[i].set_title(f'Credits Purchased (Quality ≥ {quality})', fontsize=11, fontweight='bold')
        axes[i].set_xlabel('Budget (INR)', fontsize=10)
        axes[i].set_ylabel('Posted Price (INR/tCO2e)', fontsize=10)
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'posted_price_heatmaps.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    # Plot 3: Farmer surplus analysis
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Surplus vs price (by quality threshold)
    for quality in quality_thresholds:
        subset = results_df[results_df['min_quality'] == quality]
        grouped = subset.groupby('posted_price')['total_farmer_surplus'].mean()
        axes[0, 0].plot(grouped.index, grouped.values, marker='o', label=f'Quality ≥ {quality}', linewidth=2)
    axes[0, 0].set_xlabel('Posted Price (INR/tCO2e)', fontsize=11)
    axes[0, 0].set_ylabel('Avg Total Farmer Surplus (INR)', fontsize=11)
    axes[0, 0].set_title('Farmer Surplus vs Posted Price', fontsize=12, fontweight='bold')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # Surplus vs budget
    for quality in quality_thresholds:
        subset = results_df[results_df['min_quality'] == quality]
        grouped = subset.groupby('budget')['total_farmer_surplus'].mean()
        axes[0, 1].plot(grouped.index, grouped.values, marker='s', label=f'Quality ≥ {quality}', linewidth=2)
    axes[0, 1].set_xlabel('Budget (INR)', fontsize=11)
    axes[0, 1].set_ylabel('Avg Total Farmer Surplus (INR)', fontsize=11)
    axes[0, 1].set_title('Farmer Surplus vs Budget', fontsize=12, fontweight='bold')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    
    # Participation rate vs quality threshold
    for price in [1800, 2700, 4200]:  # Show sample prices
        subset = results_df[results_df['posted_price'] == price]
        grouped = subset.groupby('min_quality')['participation_rate'].mean()
        axes[1, 0].plot(grouped.index, grouped.values, marker='o', label=f'Price: INR {price}', linewidth=2)
    axes[1, 0].set_xlabel('Minimum Quality Threshold', fontsize=11)
    axes[1, 0].set_ylabel('Participation Rate', fontsize=11)
    axes[1, 0].set_title('Participation vs Quality Filter', fontsize=12, fontweight='bold')
    axes[1, 0].yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)
    
    # Budget utilization scatter
    axes[1, 1].scatter(results_df['budget'], results_df['budget_utilization'], 
                      c=results_df['posted_price'], s=50, alpha=0.6, cmap='viridis')
    axes[1, 1].set_xlabel('Budget (INR)', fontsize=11)
    axes[1, 1].set_ylabel('Budget Utilization', fontsize=11)
    axes[1, 1].set_title('Budget Utilization Pattern', fontsize=12, fontweight='bold')
    axes[1, 1].yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y:.0%}'))
    axes[1, 1].grid(True, alpha=0.3)
    cbar = plt.colorbar(axes[1, 1].collections[0], ax=axes[1, 1])
    cbar.set_label('Posted Price (INR/tCO2e)')
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'posted_price_surplus_analysis.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    # Plot 4: Cost efficiency analysis
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Cost per credit by price
    for quality in quality_thresholds:
        subset = results_df[results_df['min_quality'] == quality]
        grouped = subset.groupby('posted_price')['cost_per_credit'].mean()
        axes[0, 0].plot(grouped.index, grouped.values, marker='o', label=f'Quality ≥ {quality}', linewidth=2)
    axes[0, 0].set_xlabel('Posted Price (INR/tCO2e)', fontsize=11)
    axes[0, 0].set_ylabel('Cost per Credit (INR/tCO2e)', fontsize=11)
    axes[0, 0].set_title('Cost Efficiency vs Posted Price', fontsize=12, fontweight='bold')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # Credits vs cost scatter (color by quality)
    for quality in quality_thresholds:
        subset = results_df[results_df['min_quality'] == quality]
        axes[0, 1].scatter(subset['total_cost'], subset['credits_purchased'], 
                          s=50, alpha=0.6, label=f'Quality ≥ {quality}')
    axes[0, 1].set_xlabel('Total Cost (INR)', fontsize=11)
    axes[0, 1].set_ylabel('Credits Purchased (tCO2e)', fontsize=11)
    axes[0, 1].set_title('Cost vs Credits Trade-off', fontsize=12, fontweight='bold')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    
    # Participation rate distribution
    axes[1, 0].hist([results_df[results_df['min_quality'] == q]['participation_rate'] 
                     for q in quality_thresholds], 
                    bins=20, label=[f'Quality ≥ {q}' for q in quality_thresholds], alpha=0.7)
    axes[1, 0].set_xlabel('Participation Rate', fontsize=11)
    axes[1, 0].set_ylabel('Frequency', fontsize=11)
    axes[1, 0].set_title('Participation Rate Distribution', fontsize=12, fontweight='bold')
    axes[1, 0].xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:.0%}'))
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3, axis='y')
    
    # Quality impact on credits
    quality_impact = results_df.groupby('min_quality').agg({
        'credits_purchased': 'mean',
        'total_cost': 'mean',
        'num_sellers': 'mean',
        'participation_rate': 'mean'
    })
    
    x = np.arange(len(quality_thresholds))
    width = 0.35
    
    ax2 = axes[1, 1].twinx()
    bars1 = axes[1, 1].bar(x - width/2, quality_impact['credits_purchased'], width, 
                           label='Credits', alpha=0.8, color='#2ecc71')
    bars2 = ax2.bar(x + width/2, quality_impact['participation_rate'] * 100, width, 
                    label='Participation %', alpha=0.8, color='#3498db')
    
    axes[1, 1].set_xlabel('Minimum Quality Threshold', fontsize=11)
    axes[1, 1].set_ylabel('Avg Credits Purchased (tCO2e)', fontsize=11)
    ax2.set_ylabel('Avg Participation Rate (%)', fontsize=11)
    axes[1, 1].set_title('Quality Filter Impact', fontsize=12, fontweight='bold')
    axes[1, 1].set_xticks(x)
    axes[1, 1].set_xticklabels(quality_thresholds)
    axes[1, 1].legend(loc='upper left')
    ax2.legend(loc='upper right')
    axes[1, 1].grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'posted_price_efficiency.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    print("✓ All visualizations saved")
    
    # Generate summary statistics
    print("\n" + "=" * 80)
    print("POSTED-PRICE VCG ANALYSIS SUMMARY")
    print("=" * 80)
    
    print(f"\nTotal tests run: {len(results_df)}")
    print(f"Credits range: {results_df['credits_purchased'].min():.2f} - {results_df['credits_purchased'].max():.2f} tCO2e")
    print(f"Cost range: INR {results_df['total_cost'].min():,.0f} - INR {results_df['total_cost'].max():,.0f}")
    print(f"Participation range: {results_df['participation_rate'].min():.1%} - {results_df['participation_rate'].max():.1%}")
    
    # Best scenarios
    print("\nBEST SCENARIOS:")
    
    best_credits = results_df.loc[results_df['credits_purchased'].idxmax()]
    print(f"\n1. Max Credits Purchased: {best_credits['credits_purchased']:.2f} tCO2e")
    print(f"   Price: INR {best_credits['posted_price']:.0f}, Budget: INR {best_credits['budget']:,.0f}, Quality: ≥{best_credits['min_quality']}")
    
    best_surplus = results_df.loc[results_df['total_farmer_surplus'].idxmax()]
    print(f"\n2. Max Farmer Surplus: INR {best_surplus['total_farmer_surplus']:,.0f}")
    print(f"   Price: INR {best_surplus['posted_price']:.0f}, Budget: INR {best_surplus['budget']:,.0f}, Quality: ≥{best_surplus['min_quality']}")
    
    best_efficiency = results_df.loc[(results_df['credits_purchased'] / results_df['total_cost']).idxmax()]
    print(f"\n3. Best Cost Efficiency: {best_efficiency['credits_purchased'] / best_efficiency['total_cost']:.6f} tCO2e/INR")
    print(f"   Price: INR {best_efficiency['posted_price']:.0f}, Budget: INR {best_efficiency['budget']:,.0f}, Quality: ≥{best_efficiency['min_quality']}")
    
    best_participation = results_df.loc[results_df['participation_rate'].idxmax()]
    print(f"\n4. Best Participation: {best_participation['participation_rate']:.1%}")
    print(f"   Price: INR {best_participation['posted_price']:.0f}, Budget: INR {best_participation['budget']:,.0f}, Quality: ≥{best_participation['min_quality']}")
    
    # Key insights by constraint
    print("\n" + "=" * 80)
    print("KEY INSIGHTS:")
    print("=" * 80)
    
    print("\n1. PRICE IMPACT:")
    price_impact = results_df.groupby('posted_price').agg({
        'credits_purchased': 'mean',
        'participation_rate': 'mean',
        'total_farmer_surplus': 'mean'
    })
    print(f"   - Higher prices → More participation ({price_impact['participation_rate'].min():.1%} to {price_impact['participation_rate'].max():.1%})")
    print(f"   - Higher prices → More farmer surplus (INR {price_impact['total_farmer_surplus'].min():,.0f} to INR {price_impact['total_farmer_surplus'].max():,.0f})")
    
    print("\n2. BUDGET IMPACT:")
    budget_impact = results_df.groupby('budget').agg({
        'budget_utilization': 'mean',
        'credits_purchased': 'mean'
    })
    print(f"   - Avg budget utilization: {budget_impact['budget_utilization'].mean():.1%}")
    print(f"   - Low budgets are fully utilized, high budgets have slack")
    
    print("\n3. QUALITY THRESHOLD IMPACT:")
    quality_impact = results_df.groupby('min_quality').agg({
        'participation_rate': 'mean',
        'credits_purchased': 'mean',
        'num_sellers': 'mean'
    })
    print(f"   - Quality filter reduces participation: {quality_impact['participation_rate'].max():.1%} → {quality_impact['participation_rate'].min():.1%}")
    print(f"   - Stricter quality → fewer but higher-quality credits")
    
    print("\n" + "=" * 80)
    print("REASONING:")
    print("- Posted-price mechanism is farmer-friendly (generates surplus)")
    print("- Budget constraints are binding for low budgets + high prices")
    print("- Quality filters trade participation for credit quality")
    print("- Optimal config depends on buyer priorities: cost vs quality vs farmer welfare")
    print("- Mechanism transparent and predictable but lacks price discovery")
    print("=" * 80)
    
    return results_df

if __name__ == "__main__":
    results = run_posted_price_vcg_analysis()
    print("\n✓ Posted-Price VCG analysis complete!")

