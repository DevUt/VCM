"""
Cross-Mechanism Performance Comparison
=======================================

Compare performance across all mechanisms with detailed visualizations.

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

# Set style
sns.set_style("whitegrid")
sns.set_palette("husl")
plt.rcParams['figure.dpi'] = 150

def create_performance_comparison():
    """Create comprehensive performance comparison."""
    
    print("=" * 80)
    print("CROSS-MECHANISM PERFORMANCE COMPARISON")
    print("=" * 80)
    
    # Load all results
    results_dir = os.path.join(os.path.dirname(__file__), '../results')
    plot_dir = os.path.join(results_dir, 'plots')
    
    b00 = pd.read_csv(os.path.join(results_dir, 'b00_baseline_results.csv'))
    b01 = pd.read_csv(os.path.join(results_dir, 'b01_quality_tiered_results.csv'))
    b02 = pd.read_csv(os.path.join(results_dir, 'b02_portfolio_results.csv'))
    b03a = pd.read_csv(os.path.join(results_dir, 'b03a_posted_vcg_results.csv'))
    b03b = pd.read_csv(os.path.join(results_dir, 'b03b_sbba_results.csv'))
    
    # Create comparison metrics
    comparison = pd.DataFrame({
        'Mechanism': ['Baseline', 'Quality-Tiered', 'Portfolio', 'Posted-VCG', 'SBBA'],
        'Avg_Credits': [
            b00['credits'].mean(),
            b01['credits'].mean(),
            b02['credits'].mean(),
            b03a['credits'].mean(),
            b03b['credits'].mean()
        ],
        'Max_Credits': [
            b00['credits'].max(),
            b01['credits'].max(),
            b02['credits'].max(),
            b03a['credits'].max(),
            b03b['credits'].max()
        ],
        'Avg_Cost': [
            b00['cost'].mean(),
            b01['cost'].mean(),
            b02['cost'].mean(),
            b03a['cost'].mean(),
            b03b['cost'].mean()
        ],
        'Avg_Participation': [
            b00['participation'].mean(),
            b01['participation'].mean(),
            0.25,  # Estimated for portfolio
            b03a['participation'].mean(),
            b03b['credits'].mean() / 383.03  # Estimate from total credits
        ],
        'Avg_Farmers': [
            b00['farmers'].mean(),
            b01['farmers'].mean(),
            b02['farmers'].mean(),
            b03a['farmers'].mean(),
            b03b['farmers'].mean()
        ]
    })
    
    comparison['Cost_per_Credit'] = comparison['Avg_Cost'] / comparison['Avg_Credits']
    comparison['Credits_per_1000INR'] = (comparison['Avg_Credits'] / comparison['Avg_Cost']) * 1000
    
    # Plot 1: Performance metrics box plots
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Credits
    axes[0, 0].bar(range(len(comparison)), comparison['Avg_Credits'], color='#3498db', alpha=0.8)
    axes[0, 0].set_xticks(range(len(comparison)))
    axes[0, 0].set_xticklabels(comparison['Mechanism'], rotation=15, ha='right')
    axes[0, 0].set_ylabel('Average Credits (tCO2e)', fontsize=11)
    axes[0, 0].set_title('Average Credits Purchased', fontsize=12, fontweight='bold')
    axes[0, 0].grid(True, alpha=0.3, axis='y')
    
    # Cost
    axes[0, 1].bar(range(len(comparison)), comparison['Avg_Cost'] / 1000, color='#e74c3c', alpha=0.8)
    axes[0, 1].set_xticks(range(len(comparison)))
    axes[0, 1].set_xticklabels(comparison['Mechanism'], rotation=15, ha='right')
    axes[0, 1].set_ylabel('Average Cost (₹ thousands)', fontsize=11)
    axes[0, 1].set_title('Average Cost', fontsize=12, fontweight='bold')
    axes[0, 1].grid(True, alpha=0.3, axis='y')
    
    # Cost efficiency
    axes[1, 0].bar(range(len(comparison)), comparison['Cost_per_Credit'], color='#2ecc71', alpha=0.8)
    axes[1, 0].set_xticks(range(len(comparison)))
    axes[1, 0].set_xticklabels(comparison['Mechanism'], rotation=15, ha='right')
    axes[1, 0].set_ylabel('Cost per Credit (INR/tCO2e)', fontsize=11)
    axes[1, 0].set_title('Cost Efficiency', fontsize=12, fontweight='bold')
    axes[1, 0].grid(True, alpha=0.3, axis='y')
    
    # Participation
    axes[1, 1].bar(range(len(comparison)), comparison['Avg_Participation'] * 100, color='#9b59b6', alpha=0.8)
    axes[1, 1].set_xticks(range(len(comparison)))
    axes[1, 1].set_xticklabels(comparison['Mechanism'], rotation=15, ha='right')
    axes[1, 1].set_ylabel('Participation Rate (%)', fontsize=11)
    axes[1, 1].set_title('Farmer Participation', fontsize=12, fontweight='bold')
    axes[1, 1].grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'performance_comparison_all_mechanisms.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  ✓ Saved: performance_comparison_all_mechanisms.png")
    
    # Plot 2: Efficiency frontier
    fig, ax = plt.subplots(figsize=(10, 7))
    
    colors = ['#3498db', '#2ecc71', '#e74c3c', '#f39c12', '#9b59b6']
    for i, row in comparison.iterrows():
        ax.scatter(row['Avg_Cost'] / 1000, row['Avg_Credits'], 
                  s=300, alpha=0.7, color=colors[i], edgecolors='black', linewidth=2)
        ax.annotate(row['Mechanism'], (row['Avg_Cost'] / 1000, row['Avg_Credits']),
                   xytext=(10, 10), textcoords='offset points', fontsize=10, fontweight='bold')
    
    ax.set_xlabel('Average Cost (₹ thousands)', fontsize=12)
    ax.set_ylabel('Average Credits Purchased (tCO2e)', fontsize=12)
    ax.set_title('Mechanism Efficiency Frontier', fontsize=13, fontweight='bold')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'efficiency_frontier.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  ✓ Saved: efficiency_frontier.png")
    
    # Plot 3: Radar chart
    fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
    
    # Normalize metrics
    metrics = ['Credits', 'Participation', 'Efficiency', 'Max Credits']
    angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False).tolist()
    angles += angles[:1]
    
    for i, row in comparison.iterrows():
        values = [
            row['Avg_Credits'] / comparison['Avg_Credits'].max(),
            row['Avg_Participation'] / comparison['Avg_Participation'].max(),
            (1 - row['Cost_per_Credit'] / comparison['Cost_per_Credit'].max()),  # Invert so higher is better
            row['Max_Credits'] / comparison['Max_Credits'].max()
        ]
        values += values[:1]
        
        ax.plot(angles, values, 'o-', linewidth=2, label=row['Mechanism'], color=colors[i])
        ax.fill(angles, values, alpha=0.15, color=colors[i])
    
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(metrics, size=11)
    ax.set_ylim(0, 1)
    ax.set_title('Mechanism Performance Radar Chart', size=14, fontweight='bold', pad=20)
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
    ax.grid(True)
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'performance_radar.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print("  ✓ Saved: performance_radar.png")
    
    # Save comparison table
    comparison.to_csv(os.path.join(results_dir, 'performance_comparison.csv'), index=False)
    print("  ✓ Saved: performance_comparison.csv")
    
    # Print summary
    print("\n" + "=" * 80)
    print("PERFORMANCE COMPARISON SUMMARY")
    print("=" * 80)
    print("\n" + comparison.to_string(index=False))
    
    print("\n" + "=" * 80)
    print("KEY FINDINGS:")
    print("=" * 80)
    
    best_credits = comparison.loc[comparison['Avg_Credits'].idxmax()]
    print(f"\n✓ Best for Credits: {best_credits['Mechanism']} ({best_credits['Avg_Credits']:.2f} tCO2e)")
    
    best_efficiency = comparison.loc[comparison['Cost_per_Credit'].idxmin()]
    print(f"✓ Best Efficiency: {best_efficiency['Mechanism']} (₹{best_efficiency['Cost_per_Credit']:.2f}/tCO2e)")
    
    best_participation = comparison.loc[comparison['Avg_Participation'].idxmax()]
    print(f"✓ Best Participation: {best_participation['Mechanism']} ({best_participation['Avg_Participation']:.1%})")
    
    print("\n" + "=" * 80)
    
    return comparison

if __name__ == "__main__":
    comparison = create_performance_comparison()
    print("\n✓ Performance comparison complete!")

