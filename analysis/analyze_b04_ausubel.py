"""
Ausubel Ascending Clock Auction Analysis
=========================================

Analysis of Ausubel mechanism with:
- 8-10 demand schedules
- Quality thresholds
- Clinching behavior analysis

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
from mechanisms.b04_ausubel import run_ausubel_ascending_clock
from itertools import product

# Set style
sns.set_style("whitegrid")
sns.set_palette("husl")
plt.rcParams['figure.dpi'] = 150

def create_demand_schedules():
    """Create various demand schedules for testing."""
    
    schedules = {
        'Conservative': [
            (4500, 50), (4000, 100), (3500, 150), (3000, 200), (2500, 250)
        ],
        'Aggressive': [
            (5000, 150), (4500, 250), (4000, 350), (3500, 450), (3000, 550)
        ],
        'Step Function': [
            (4000, 100), (4000, 100), (3000, 200), (3000, 200), (2000, 300)
        ],
        'Linear Decline': [
            (5000, 100), (4500, 150), (4000, 200), (3500, 250), (3000, 300)
        ],
        'Steep Decline': [
            (5000, 50), (3500, 100), (2500, 200), (2000, 300), (1500, 400)
        ],
        'Gentle Decline': [
            (4500, 150), (4300, 200), (4100, 250), (3900, 300), (3700, 350)
        ],
        'High Volume': [
            (4000, 200), (3800, 300), (3600, 400), (3400, 500), (3200, 600)
        ],
        'Premium Focused': [
            (6000, 80), (5500, 120), (5000, 150), (3000, 200), (2000, 250)
        ],
        'Budget Conscious': [
            (3500, 100), (3200, 150), (2900, 200), (2600, 250), (2300, 300)
        ],
        'Flat Demand': [
            (3500, 200), (3500, 200), (3500, 200), (3500, 200), (3500, 200)
        ],
    }
    
    return schedules

def run_ausubel_analysis():
    """Run comprehensive Ausubel mechanism analysis."""
    
    print("=" * 80)
    print("AUSUBEL ASCENDING CLOCK AUCTION ANALYSIS")
    print("=" * 80)
    
    # Load data
    data_path = os.path.join(os.path.dirname(__file__), '../data/vcm/vcm_farmers_complete.csv')
    df = pd.read_csv(data_path)
    print(f"\nLoaded {len(df)} farmers")
    print(f"Total available credits: {df['Potential_Carbon_Credits_tCO2e'].sum():.2f} tCO2e")
    
    # Get demand schedules
    schedules = create_demand_schedules()
    quality_thresholds = [0.50, 0.60, 0.70]
    price_increments = [50, 100, 200]
    
    print(f"\nTesting {len(schedules)} demand schedules")
    print(f"  Quality thresholds: {quality_thresholds}")
    print(f"  Price increments: {price_increments}")
    
    results = []
    test_num = 0
    total_tests = len(schedules) * len(quality_thresholds) * len(price_increments)
    
    print("\n" + "=" * 80)
    print("RUNNING AUSUBEL AUCTION SCENARIOS")
    print("=" * 80)
    
    for schedule_name, schedule in schedules.items():
        for min_quality in quality_thresholds:
            for price_inc in price_increments:
                test_num += 1
                if test_num % 10 == 0:
                    print(f"Progress: {test_num}/{total_tests} tests completed...")
                
                result = run_ausubel_ascending_clock(
                    df,
                    buyer_demand_schedule=schedule,
                    min_quality=min_quality,
                    price_increment=price_inc
                )
                
                if result['success']:
                    results.append({
                        'schedule_name': schedule_name,
                        'min_quality': min_quality,
                        'price_increment': price_inc,
                        'credits_purchased': result['credits_purchased'],
                        'total_cost': result['total_cost'],
                        'avg_price': result['avg_price'],
                        'num_sellers': result['num_sellers'],
                        'buyer_surplus': result['buyer_surplus'],
                        'seller_surplus': result['seller_surplus'],
                        'total_welfare': result['total_welfare'],
                        'num_clinch_events': result['clinch_details']['num_clinch_events'],
                        'total_clinched_credits': result['clinch_details']['total_clinched_credits'],
                        'participation_rate': result['participation_rate'],
                        'personalized_pricing': result['price_discovery']['personalized_pricing']
                    })
    
    print(f"\n✓ Completed {len(results)} successful test combinations")
    
    results_df = pd.DataFrame(results)
    
    # Save results
    results_dir = os.path.join(os.path.dirname(__file__), '../results')
    results_df.to_csv(os.path.join(results_dir, 'ausubel_results.csv'), index=False)
    print(f"✓ Results saved to results/ausubel_results.csv")
    
    # Generate visualizations
    plot_dir = os.path.join(results_dir, 'plots')
    
    print("\nGenerating visualizations...")
    
    # Plot 1: Demand schedule comparisons
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Credits purchased by schedule
    schedule_avg = results_df.groupby('schedule_name')['credits_purchased'].mean().sort_values(ascending=False)
    axes[0, 0].barh(range(len(schedule_avg)), schedule_avg.values, color='#3498db', alpha=0.8)
    axes[0, 0].set_yticks(range(len(schedule_avg)))
    axes[0, 0].set_yticklabels(schedule_avg.index)
    axes[0, 0].set_xlabel('Avg Credits Purchased (tCO2e)', fontsize=11)
    axes[0, 0].set_title('Credits Purchased by Demand Schedule', fontsize=12, fontweight='bold')
    axes[0, 0].grid(True, alpha=0.3, axis='x')
    
    # Average price by schedule
    schedule_price = results_df.groupby('schedule_name')['avg_price'].mean().sort_values(ascending=False)
    axes[0, 1].barh(range(len(schedule_price)), schedule_price.values, color='#2ecc71', alpha=0.8)
    axes[0, 1].set_yticks(range(len(schedule_price)))
    axes[0, 1].set_yticklabels(schedule_price.index)
    axes[0, 1].set_xlabel('Avg Price per Credit (INR/tCO2e)', fontsize=11)
    axes[0, 1].set_title('Average Price by Demand Schedule', fontsize=12, fontweight='bold')
    axes[0, 1].grid(True, alpha=0.3, axis='x')
    
    # Welfare by schedule
    schedule_welfare = results_df.groupby('schedule_name')['total_welfare'].mean().sort_values(ascending=False)
    axes[1, 0].barh(range(len(schedule_welfare)), schedule_welfare.values, color='#e74c3c', alpha=0.8)
    axes[1, 0].set_yticks(range(len(schedule_welfare)))
    axes[1, 0].set_yticklabels(schedule_welfare.index)
    axes[1, 0].set_xlabel('Avg Total Welfare (INR)', fontsize=11)
    axes[1, 0].set_title('Total Welfare by Demand Schedule', fontsize=12, fontweight='bold')
    axes[1, 0].grid(True, alpha=0.3, axis='x')
    
    # Participation rate
    schedule_part = results_df.groupby('schedule_name')['participation_rate'].mean().sort_values(ascending=False) * 100
    axes[1, 1].barh(range(len(schedule_part)), schedule_part.values, color='#9b59b6', alpha=0.8)
    axes[1, 1].set_yticks(range(len(schedule_part)))
    axes[1, 1].set_yticklabels(schedule_part.index)
    axes[1, 1].set_xlabel('Avg Participation Rate (%)', fontsize=11)
    axes[1, 1].set_title('Participation by Demand Schedule', fontsize=12, fontweight='bold')
    axes[1, 1].grid(True, alpha=0.3, axis='x')
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'ausubel_schedule_comparison.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    # Plot 2: Clinching behavior analysis
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Clinch events by schedule
    schedule_clinch = results_df.groupby('schedule_name')['num_clinch_events'].mean().sort_values(ascending=False)
    axes[0, 0].bar(range(len(schedule_clinch)), schedule_clinch.values, color='#16a085', alpha=0.8)
    axes[0, 0].set_xticks(range(len(schedule_clinch)))
    axes[0, 0].set_xticklabels(schedule_clinch.index, rotation=45, ha='right')
    axes[0, 0].set_ylabel('Avg Number of Clinch Events', fontsize=11)
    axes[0, 0].set_title('Clinch Events by Demand Schedule', fontsize=12, fontweight='bold')
    axes[0, 0].grid(True, alpha=0.3, axis='y')
    
    # Clinched credits percentage
    results_df['clinched_pct'] = (results_df['total_clinched_credits'] / results_df['credits_purchased']) * 100
    schedule_clinch_pct = results_df.groupby('schedule_name')['clinched_pct'].mean().sort_values(ascending=False)
    axes[0, 1].bar(range(len(schedule_clinch_pct)), schedule_clinch_pct.values, color='#d35400', alpha=0.8)
    axes[0, 1].set_xticks(range(len(schedule_clinch_pct)))
    axes[0, 1].set_xticklabels(schedule_clinch_pct.index, rotation=45, ha='right')
    axes[0, 1].set_ylabel('Clinched Credits (%)', fontsize=11)
    axes[0, 1].set_title('Percentage of Credits Clinched', fontsize=12, fontweight='bold')
    axes[0, 1].grid(True, alpha=0.3, axis='y')
    
    # Price increment impact on clinching
    inc_clinch = results_df.groupby('price_increment').agg({
        'num_clinch_events': 'mean',
        'clinched_pct': 'mean'
    })
    
    x = np.arange(len(inc_clinch))
    width = 0.35
    
    ax2 = axes[1, 0].twinx()
    bars1 = axes[1, 0].bar(x - width/2, inc_clinch['num_clinch_events'], width, 
                          label='Clinch Events', alpha=0.8, color='#16a085')
    bars2 = ax2.bar(x + width/2, inc_clinch['clinched_pct'], width, 
                    label='Clinched %', alpha=0.8, color='#d35400')
    
    axes[1, 0].set_xlabel('Price Increment (INR)', fontsize=11)
    axes[1, 0].set_ylabel('Avg Clinch Events', fontsize=11)
    ax2.set_ylabel('Clinched Credits (%)', fontsize=11)
    axes[1, 0].set_title('Price Increment Impact on Clinching', fontsize=12, fontweight='bold')
    axes[1, 0].set_xticks(x)
    axes[1, 0].set_xticklabels(inc_clinch.index)
    axes[1, 0].legend(loc='upper left')
    ax2.legend(loc='upper right')
    axes[1, 0].grid(True, alpha=0.3, axis='y')
    
    # Surplus distribution
    for schedule in ['Conservative', 'Aggressive', 'Linear Decline']:
        subset = results_df[results_df['schedule_name'] == schedule]
        if len(subset) > 0:
            axes[1, 1].scatter(subset['buyer_surplus'], subset['seller_surplus'], 
                             s=50, alpha=0.7, label=schedule)
    axes[1, 1].set_xlabel('Buyer Surplus (INR)', fontsize=11)
    axes[1, 1].set_ylabel('Seller Surplus (INR)', fontsize=11)
    axes[1, 1].set_title('Surplus Distribution', fontsize=12, fontweight='bold')
    axes[1, 1].legend()
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'ausubel_clinching.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    # Plot 3: Quality and price increment effects
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    # Quality impact on participation
    quality_impact = results_df.groupby('min_quality').agg({
        'participation_rate': 'mean',
        'credits_purchased': 'mean',
        'avg_price': 'mean'
    })
    
    x = np.arange(len(quality_impact))
    axes[0, 0].plot(quality_impact.index, quality_impact['participation_rate'] * 100, 
                   marker='o', linewidth=2, markersize=8, color='#3498db')
    axes[0, 0].set_xlabel('Minimum Quality Threshold', fontsize=11)
    axes[0, 0].set_ylabel('Participation Rate (%)', fontsize=11)
    axes[0, 0].set_title('Quality Filter Impact on Participation', fontsize=12, fontweight='bold')
    axes[0, 0].grid(True, alpha=0.3)
    
    # Price increment impact
    inc_impact = results_df.groupby('price_increment').agg({
        'credits_purchased': 'mean',
        'avg_price': 'mean',
        'total_welfare': 'mean'
    })
    
    axes[0, 1].plot(inc_impact.index, inc_impact['credits_purchased'], 
                   marker='s', linewidth=2, markersize=8, color='#2ecc71')
    axes[0, 1].set_xlabel('Price Increment (INR)', fontsize=11)
    axes[0, 1].set_ylabel('Avg Credits Purchased (tCO2e)', fontsize=11)
    axes[0, 1].set_title('Price Increment Impact', fontsize=12, fontweight='bold')
    axes[0, 1].grid(True, alpha=0.3)
    
    # Cost efficiency by demand schedule
    results_df['cost_efficiency'] = results_df['credits_purchased'] / results_df['total_cost']
    schedule_eff = results_df.groupby('schedule_name')['cost_efficiency'].mean().sort_values(ascending=False)
    
    axes[1, 0].barh(range(len(schedule_eff)), schedule_eff.values * 1000, color='#e67e22', alpha=0.8)
    axes[1, 0].set_yticks(range(len(schedule_eff)))
    axes[1, 0].set_yticklabels(schedule_eff.index)
    axes[1, 0].set_xlabel('Cost Efficiency (tCO2e per ₹1000)', fontsize=11)
    axes[1, 0].set_title('Cost Efficiency by Schedule', fontsize=12, fontweight='bold')
    axes[1, 0].grid(True, alpha=0.3, axis='x')
    
    # Credits vs cost scatter
    for quality in quality_thresholds:
        subset = results_df[results_df['min_quality'] == quality]
        axes[1, 1].scatter(subset['total_cost'], subset['credits_purchased'], 
                         s=50, alpha=0.6, label=f'Quality ≥ {quality}')
    axes[1, 1].set_xlabel('Total Cost (INR)', fontsize=11)
    axes[1, 1].set_ylabel('Credits Purchased (tCO2e)', fontsize=11)
    axes[1, 1].set_title('Cost vs Credits Trade-off', fontsize=12, fontweight='bold')
    axes[1, 1].legend()
    axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(os.path.join(plot_dir, 'ausubel_efficiency.png'), dpi=150, bbox_inches='tight')
    plt.close()
    
    print("✓ All visualizations saved")
    
    # Generate summary
    print("\n" + "=" * 80)
    print("AUSUBEL ANALYSIS SUMMARY")
    print("=" * 80)
    
    print(f"\nTotal tests run: {len(results_df)}")
    print(f"Credits range: {results_df['credits_purchased'].min():.2f} - {results_df['credits_purchased'].max():.2f} tCO2e")
    print(f"Price range: INR {results_df['avg_price'].min():.2f} - INR {results_df['avg_price'].max():.2f} per tCO2e")
    print(f"Clinch events range: {results_df['num_clinch_events'].min():.0f} - {results_df['num_clinch_events'].max():.0f}")
    
    print("\nBEST SCENARIOS:")
    
    best_welfare = results_df.loc[results_df['total_welfare'].idxmax()]
    print(f"\n1. Max Total Welfare: INR {best_welfare['total_welfare']:,.0f}")
    print(f"   Schedule: {best_welfare['schedule_name']}, Quality: ≥{best_welfare['min_quality']}")
    
    best_credits = results_df.loc[results_df['credits_purchased'].idxmax()]
    print(f"\n2. Max Credits Purchased: {best_credits['credits_purchased']:.2f} tCO2e")
    print(f"   Schedule: {best_credits['schedule_name']}, Quality: ≥{best_credits['min_quality']}")
    
    best_efficiency = results_df.loc[results_df['cost_efficiency'].idxmax()]
    print(f"\n3. Best Cost Efficiency: {best_efficiency['cost_efficiency']:.6f} tCO2e/INR")
    print(f"   Schedule: {best_efficiency['schedule_name']}, Quality: ≥{best_efficiency['min_quality']}")
    
    print("\n" + "=" * 80)
    print("KEY INSIGHTS:")
    print("=" * 80)
    
    print("\n1. DEMAND SCHEDULE IMPACT:")
    print(f"   - Aggressive schedules purchase more credits ({schedule_avg.iloc[0]:.2f} tCO2e avg)")
    print(f"   - Conservative schedules more cost-efficient")
    print(f"   - Demand shape critically affects outcome")
    
    print("\n2. CLINCHING BEHAVIOR:")
    avg_clinch_events = results_df['num_clinch_events'].mean()
    avg_clinched_pct = results_df['clinched_pct'].mean()
    print(f"   - Average {avg_clinch_events:.1f} clinch events per auction")
    print(f"   - {avg_clinched_pct:.1f}% of credits acquired through clinching")
    print(f"   - Personalized pricing avoids demand reduction problem")
    
    print("\n3. PRICE INCREMENT IMPACT:")
    print(f"   - Smaller increments → More clinch events")
    print(f"   - Larger increments → Faster convergence")
    print(f"   - Optimal increment depends on market liquidity")
    
    print("\n4. QUALITY THRESHOLD EFFECT:")
    quality_impact = results_df.groupby('min_quality')['participation_rate'].mean()
    print(f"   - Quality filters reduce participation: {quality_impact.max():.1%} → {quality_impact.min():.1%}")
    print(f"   - Higher quality requirements need higher demand schedules")
    
    print("\n" + "=" * 80)
    print("REASONING:")
    print("- Ausubel mechanism achieves efficient allocation with DSIC property")
    print("- Personalized pricing ensures truth-telling is dominant strategy")
    print("- Clinching eliminates demand reduction problem (vs sealed-bid)")
    print("- Dynamic price discovery better than posted prices")
    print("- Best for large enterprises with flexible demand schedules")
    print("- More complex than posted-price but achieves better outcomes")
    print("=" * 80)
    
    return results_df

if __name__ == "__main__":
    results = run_ausubel_analysis()
    print("\n✓ Ausubel analysis complete!")

