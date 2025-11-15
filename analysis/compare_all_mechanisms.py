"""
Complete Mechanism Comparison and Analysis
===========================================

Comprehensive comparison of all mechanisms with optimal parameter identification.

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

def load_all_results():
    """Load results from all mechanism analyses."""
    results_dir = os.path.join(os.path.dirname(__file__), '../results')
    
    results = {}
    results['baseline'] = pd.read_csv(os.path.join(results_dir, 'baseline_results.csv'))
    results['quality_weights'] = pd.read_csv(os.path.join(results_dir, 'quality_weight_sensitivity.csv'))
    results['tier_boundaries'] = pd.read_csv(os.path.join(results_dir, 'tier_boundary_sensitivity.csv'))
    results['price_ranges'] = pd.read_csv(os.path.join(results_dir, 'price_range_analysis.csv'))
    results['posted_vcg'] = pd.read_csv(os.path.join(results_dir, 'posted_price_vcg_results.csv'))
    results['sbba'] = pd.read_csv(os.path.join(results_dir, 'sbba_results.csv'))
    
    return results

def compare_all_mechanisms():
    """Run comprehensive comparison of all mechanisms."""
    
    print("=" * 80)
    print("COMPREHENSIVE MECHANISM COMPARISON")
    print("=" * 80)
    
    # Load all results
    results = load_all_results()
    
    # Create comparison summary
    summary = []
    
    # Baseline
    baseline = results['baseline']
    summary.append({
        'Mechanism': 'Baseline',
        'Avg Credits': baseline['credits_purchased'].mean(),
        'Avg Cost': baseline['total_cost'].mean(),
        'Avg Participation': baseline['participation_rate'].mean(),
        'Cost per Credit': (baseline['total_cost'] / baseline['credits_purchased']).mean(),
        'Max Credits': baseline['credits_purchased'].max(),
        'Tests Run': len(baseline)
    })
    
    # Posted-Price VCG
    vcg = results['posted_vcg']
    summary.append({
        'Mechanism': 'Posted-Price VCG',
        'Avg Credits': vcg['credits_purchased'].mean(),
        'Avg Cost': vcg['total_cost'].mean(),
        'Avg Participation': vcg['participation_rate'].mean(),
        'Cost per Credit': vcg['cost_per_credit'].mean(),
        'Max Credits': vcg['credits_purchased'].max(),
        'Tests Run': len(vcg)
    })
    
    # SBBA
    sbba = results['sbba']
    summary.append({
        'Mechanism': 'SBBA',
        'Avg Credits': sbba['credits_purchased'].mean(),
        'Avg Cost': sbba['total_cost'].mean(),
        'Avg Participation': sbba['participation_rate'].mean(),
        'Cost per Credit': (sbba['total_cost'] / sbba['credits_purchased']).mean(),
        'Max Credits': sbba['credits_purchased'].max(),
        'Tests Run': len(sbba)
    })
    
    summary_df = pd.DataFrame(summary)
    
    # Save summary
    results_dir = os.path.join(os.path.dirname(__file__), '../results')
    summary_df.to_csv(os.path.join(results_dir, 'mechanism_comparison_summary.csv'), index=False)
    
    # Generate comparison visualizations
    plot_dir = os.path.join(results_dir, 'plots')
    
    # Plot 1: Box plots of key metrics
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Credits comparison
    credits_data = [
        baseline['credits_purchased'],
        vcg['credits_purchased'],
        sbba['credits_purchased']
    ]
    axes[0, 0].boxplot(credits_data, labels=['Baseline', 'Posted-VCG', 'SBBA'])
    axes[0, 0].set_ylabel('Credits Purchased (tCO2e)')
    axes[0, 0].set_title('Credits Distribution by Mechanism', fontweight='bold')
    axes[0, 0].grid(True, alpha=0.3, axis='y')
    
    # Cost comparison
    cost_data = [
        baseline['total_cost'],
        vcg['total_cost'],
        sbba['total_cost']
    ]
    axes[0, 1].boxplot(cost_data, labels=['Baseline', 'Posted-VCG', 'SBBA'])
    axes[0, 1].set_ylabel('Total Cost (INR)')
    axes[0, 1].set_title('Cost Distribution by Mechanism', fontweight='bold')
    axes[0, 1].grid(True, alpha=0.3, axis='y')
    
    # Participation comparison
    part_data = [
        baseline['participation_rate'] * 100,
        vcg['participation_rate'] * 100,
        sbba['participation_rate'] * 100
    ]
    axes[1, 0].boxplot(part_data, labels=['Baseline', 'Posted-VCG', 'SBBA'])
    axes[1, 0].set_ylabel('Participation Rate (%)')
    axes[1, 0].set_title('Participation Distribution by Mechanism', fontweight='bold')
    axes[1, 0].grid(True, alpha=0.3, axis='y')
    
    # Cost efficiency
    axes[1, 1].bar(summary_df['Mechanism'], summary_df['Cost per Credit'], alpha=0.8)
    axes[1, 1].set_ylabel('Cost per Credit (INR/tCO2e)')
    axes[1, 1].set_title('Cost Efficiency Comparison', fontweight='bold')
    axes[1, 1].grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'final_mechanism_comparison.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    # Plot 2: Heatmap comparison
    fig, ax = plt.subplots(figsize=(10, 6))
    
    metrics_for_heatmap = summary_df[['Mechanism', 'Avg Credits', 'Avg Participation', 'Cost per Credit']].set_index('Mechanism')
    
    # Normalize for heatmap
    normalized = (metrics_for_heatmap - metrics_for_heatmap.min()) / (metrics_for_heatmap.max() - metrics_for_heatmap.min())
    
    sns.heatmap(normalized.T, annot=metrics_for_heatmap.T.values, fmt='.1f', 
                cmap='RdYlGn', ax=ax, cbar_kws={'label': 'Normalized Score'})
    ax.set_title('Mechanism Performance Heatmap', fontsize=14, fontweight='bold')
    ax.set_xlabel('Mechanism', fontsize=12)
    ax.set_ylabel('Metric', fontsize=12)
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'mechanism_heatmap.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    # Identify optimal parameters for each mechanism
    optimal_params = []
    
    # Baseline optimal
    best_baseline = baseline.loc[baseline['credits_purchased'].idxmax()]
    optimal_params.append({
        'Mechanism': 'Baseline',
        'Objective': 'Max Credits',
        'Parameters': f"Price: INR {best_baseline['posted_price']}, Budget: {best_baseline['budget']}",
        'Credits': best_baseline['credits_purchased'],
        'Cost': best_baseline['total_cost']
    })
    
    # Posted-VCG optimal
    best_vcg = vcg.loc[vcg['credits_purchased'].idxmax()]
    optimal_params.append({
        'Mechanism': 'Posted-Price VCG',
        'Objective': 'Max Credits',
        'Parameters': f"Price: INR {best_vcg['posted_price']}, Budget: INR {best_vcg['budget']}, Quality: >={best_vcg['min_quality']}",
        'Credits': best_vcg['credits_purchased'],
        'Cost': best_vcg['total_cost']
    })
    
    # SBBA optimal (max welfare)
    best_sbba = sbba.loc[sbba['total_welfare'].idxmax()]
    optimal_params.append({
        'Mechanism': 'SBBA',
        'Objective': 'Max Welfare',
        'Parameters': f"Valuation: INR {best_sbba['buyer_valuation']}, Target: {best_sbba['target_credits']} tCO2e",
        'Credits': best_sbba['credits_purchased'],
        'Cost': best_sbba['total_cost']
    })
    
    optimal_df = pd.DataFrame(optimal_params)
    optimal_df.to_csv(os.path.join(results_dir, 'optimal_parameters.csv'), index=False)
    
    print("\n" + "=" * 80)
    print("COMPREHENSIVE COMPARISON SUMMARY")
    print("=" * 80)
    
    print("\nMechanism Performance:")
    print(summary_df.to_string(index=False))
    
    print("\n\nOptimal Parameters:")
    print(optimal_df.to_string(index=False))
    
    print("\n" + "=" * 80)
    print("KEY INSIGHTS:")
    print("=" * 80)
    
    print("\n1. CREDITS PURCHASED:")
    print(f"   Best: {summary_df.loc[summary_df['Max Credits'].idxmax(), 'Mechanism']}")
    print(f"   Range: {summary_df['Max Credits'].min():.2f} - {summary_df['Max Credits'].max():.2f} tCO2e")
    
    print("\n2. COST EFFICIENCY:")
    best_eff = summary_df.loc[summary_df['Cost per Credit'].idxmin()]
    print(f"   Best: {best_eff['Mechanism']} at INR {best_eff['Cost per Credit']:.2f}/tCO2e")
    
    print("\n3. PARTICIPATION:")
    best_part = summary_df.loc[summary_df['Avg Participation'].idxmax()]
    print(f"   Best: {best_part['Mechanism']} at {best_part['Avg Participation']:.1%}")
    
    print("\n4. MECHANISM SELECTION GUIDE:")
    print("   - Baseline: Simple, transparent, good for small-scale")
    print("   - Posted-Price VCG: Farmer-friendly, generates surplus")
    print("   - SBBA: Fair surplus split, zero intermediary profit")
    print("   - Quality-Tiered: When quality differentiation matters")
    
    print("\n" + "=" * 80)
    
    return summary_df, optimal_df

if __name__ == "__main__":
    summary, optimal = compare_all_mechanisms()
    print("\n✓ Final comparison complete!")
    print(f"\n✓ Results saved to results/")
    print(f"✓ Plots saved to results/plots/")

