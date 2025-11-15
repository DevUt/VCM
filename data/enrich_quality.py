"""
VCM Data Enrichment Module
==========================

Takes the RAW base data and derives all necessary metrics
for the mechanisms, including:

PART 1: Core Metrics (Costs & Credits)
  - Potential Carbon Credits
  - Cost per Credit
  - Farmer Bid Price

PART 2: Quality Metrics
  - Vintage, Season, Additionality, Permanence, Co-benefits scores
  - Overall Credit Quality Score
  - Quality Tier

Author: VCM Research Team
Date: 2024
"""

import pandas as pd
import numpy as np
from typing import Optional


def enrich_with_all_metrics(
    df_base: pd.DataFrame,
    current_year: int = 2024,
    quality_weights: Optional[dict] = None
) -> pd.DataFrame:
    """
    Enriches raw farmer data with core metrics and quality scores.
    
    Args:
        df_base: Base farmer DataFrame (must have raw fields)
        current_year: Current year for vintage calculations
        quality_weights: Custom weights for overall score
    
    Returns:
        DataFrame with all base and derived columns.
    """
    
    if quality_weights is None:
        quality_weights = {
            'additionality': 0.30,
            'permanence': 0.25,
            'vintage': 0.15,
            'co_benefits': 0.15,
            'season': 0.15
        }
    
    df = df_base.copy()
    n = len(df)
    rng = np.random.default_rng(42)
    
    print(f"[+] Enriching {n} farmers with derived metrics...")
    
    # ====================================================================
    # PART 0: DERIVE SOIL TYPE (function of State)
    # ====================================================================
    
    print("[+] PART 0: Deriving soil type from state...")
    
    # Soil categories
    SOIL_CATEGORIES = ['Alluvial', 'Black', 'Red', 'Laterite', 'Sandy']
    
    # Define the conditional probability map: P(Soil | State)
    STATE_SOIL_MAP = {
        # 'State': [P(Alluvial), P(Black), P(Red), P(Laterite), P(Sandy)]
        
        # Alluvial dominant (Indo-Gangetic)
        "Punjab":        [0.95, 0.00, 0.02, 0.01, 0.02],
        "Bihar":         [0.95, 0.00, 0.02, 0.01, 0.02],
        "Uttar Pradesh": [0.95, 0.00, 0.02, 0.01, 0.02],
        
        # Black dominant (Deccan/Central)
        "Maharashtra":   [0.00, 0.90, 0.00, 0.10, 0.00],  # 10% for coastal laterite
        "Madhya Pradesh": [0.05, 0.70, 0.25, 0.00, 0.00],  # MP has large Red soil areas
        
        # Mixed / Other dominant
        "Rajasthan":     [0.05, 0.00, 0.00, 0.00, 0.95],  # 95% for Sandy/Arid
        "Karnataka":     [0.00, 0.50, 0.35, 0.15, 0.00],  # 50% Black, rest Red/Laterite
        "Tamil Nadu":    [0.05, 0.05, 0.75, 0.15, 0.00],  # 90% Other -> 75% Red, 15% Laterite
        "Gujarat":       [0.30, 0.40, 0.05, 0.05, 0.20]   # Very mixed: Alluvial, Black, Sandy(Kutch)
    }
    
    # Generate soil type for each farmer based on their state
    soil_type = np.empty(n, dtype=object)
    for i in range(n):
        state = df.iloc[i]['State']
        if state in STATE_SOIL_MAP:
            soil_probs = STATE_SOIL_MAP[state]
            soil_type[i] = rng.choice(SOIL_CATEGORIES, p=soil_probs)
        else:
            # Fallback for any unexpected states
            soil_type[i] = rng.choice(SOIL_CATEGORIES)
    
    df['Soil_Type'] = soil_type
    
    # ====================================================================
    # PART 1: DERIVE CORE METRICS (Credits, Costs, Bid Price)
    # ====================================================================
    
    print("[+] PART 1: Deriving core credits and costs...")
    
    # --- 1a. Derive Potential Credits ---
    
    # Credit rate per hectare (tCO2e/ha) based on Practice
    credit_rate_per_ha = np.zeros(n)
    for i in range(n):
        if df.iloc[i]['Practice'] == "Zero_Tillage":
            credit_rate_per_ha[i] = rng.uniform(1.0, 2.5)
        elif df.iloc[i]['Practice'] == "Alternate_Wetting_Drying":
            credit_rate_per_ha[i] = rng.uniform(1.2, 3.0)
        elif df.iloc[i]['Practice'] == "Biochar_Application":
            credit_rate_per_ha[i] = rng.uniform(2.0, 4.5)
        elif df.iloc[i]['Practice'] == "Conservation_Tillage":
            credit_rate_per_ha[i] = rng.uniform(0.8, 2.0)
        else:  # Cover_Cropping
            credit_rate_per_ha[i] = rng.uniform(0.3, 1.5)
    
    df['Credit_Rate_per_ha_tCO2e'] = credit_rate_per_ha.round(3)
    
    # Area eligible (ha)
    df['Area_Eligible_ha'] = (df['Landholding_ha'] * df['Area_Eligible_Pct']).round(2)
    
    # Total potential credits
    df['Potential_Carbon_Credits_tCO2e'] = (df['Credit_Rate_per_ha_tCO2e'] * df['Area_Eligible_ha']).round(2)

    # --- 1b. Derive Costs and Bid Price ---
    
    # Tree Planting Cost (OG cost) based on Soil_Type
    tree_planting_cost_per_ha = np.zeros(n)
    for i in range(n):
        if df.iloc[i]['Soil_Type'] == "Alluvial":
            tree_planting_cost_per_ha[i] = rng.normal(4000, 500)
        elif df.iloc[i]['Soil_Type'] == "Black":
            tree_planting_cost_per_ha[i] = rng.normal(4500, 600)
        elif df.iloc[i]['Soil_Type'] == "Red":
            tree_planting_cost_per_ha[i] = rng.normal(5000, 700)
        elif df.iloc[i]['Soil_Type'] == "Laterite":
            tree_planting_cost_per_ha[i] = rng.normal(6500, 800)
        elif df.iloc[i]['Soil_Type'] == "Sandy":
            tree_planting_cost_per_ha[i] = rng.normal(6000, 750)
        else:
            tree_planting_cost_per_ha[i] = rng.normal(5000, 700)
            
    df['Tree_Planting_Cost_per_ha_INR'] = np.clip(tree_planting_cost_per_ha, 1000, 15000).round(2)
    
    # Total cost = OG cost
    df['Total_Cost_per_ha_INR'] = df['Tree_Planting_Cost_per_ha_INR']
    
    # Cost per credit
    cost_per_credit = np.where(
        df['Credit_Rate_per_ha_tCO2e'] > 0.01,
        df['Total_Cost_per_ha_INR'] / df['Credit_Rate_per_ha_tCO2e'],
        df['Total_Cost_per_ha_INR'] / 0.01
    )
    df['Cost_per_Credit_INR_per_tCO2e'] = cost_per_credit.round(2)
    
    # Farmer's bid price (cost + markup)
    markup_pct = rng.uniform(0.05, 0.25, n)  # 5-25% markup
    df['b_i_Bid_Price_INR_per_tCO2e'] = (df['Cost_per_Credit_INR_per_tCO2e'] * (1 + markup_pct)).round(2)
    
    # ====================================================================
    # PART 2: DERIVE QUALITY METRICS
    # ====================================================================
    
    print("[+] PART 2: Deriving quality scores...")
    
    # --- 2a. VINTAGE QUALITY ---
    years_old = current_year - df['Vintage_Year'].values
    vintage_quality = np.clip(1.0 - (years_old * 0.12), 0.3, 1.0).round(3)
    df['Vintage_Quality_Score'] = vintage_quality
    
    # --- 2b. SEASON QUALITY ---
    season_quality = np.zeros(n)
    for i in range(n):
        practice = df.iloc[i]['Practice']
        season = df.iloc[i]['Season']
        if practice == "Alternate_Wetting_Drying" and season == "Kharif":
            season_quality[i] = rng.uniform(0.85, 1.0)
        elif practice == "Zero_Tillage" and season == "Rabi":
            season_quality[i] = rng.uniform(0.80, 0.95)
        elif practice == "Cover_Cropping" and season == "Zaid":
            season_quality[i] = rng.uniform(0.75, 0.90)
        else:
            season_quality[i] = rng.uniform(0.50, 0.75)
    df['Season_Quality_Score'] = season_quality.round(3)
    
    # --- 2c. ADDITIONALITY ---
    baseline_adoption = rng.beta(1.5, 6.0, n)
    financial_barrier = rng.beta(3, 2, n)
    policy_support = rng.beta(2, 3, n)
    additionality = (
        (1 - baseline_adoption) * 0.4 +
        financial_barrier * 0.4 +
        (1 - policy_support) * 0.2
    ).round(3)
    df['Additionality_Score'] = additionality
    
    # --- 2d. PERMANENCE ---
    practice_risk = np.zeros(n)
    for i in range(n):
        practice = df.iloc[i]['Practice']
        if practice == "Biochar_Application":
            practice_risk[i] = 0.08
        elif practice == "Zero_Tillage":
            practice_risk[i] = 0.12
        elif practice == "Conservation_Tillage":
            practice_risk[i] = 0.15
        elif practice == "Alternate_Wetting_Drying":
            practice_risk[i] = 0.20
        else:  # Cover_Cropping
            practice_risk[i] = 0.30
            
    tenure_risk = np.where(
        df['Land_Tenure'] == "Owned", 0.0,
        np.where(df['Land_Tenure'] == "Leased", 0.12, 0.06)
    )
    experience_years = df['Farmer_Experience_Years'].values
    experience_reduction = np.clip(experience_years / 30 * 0.08, 0, 0.08)
    permanence_risk = np.clip(
        practice_risk + tenure_risk - experience_reduction,
        0.05, 0.50
    )
    permanence_quality = (1 - permanence_risk).round(3)
    df['Permanence_Risk_Score'] = permanence_risk.round(3)
    df['Permanence_Quality_Score'] = permanence_quality
    
    # --- 2e. CO-BENEFITS ---
    water_benefit = np.zeros(n)
    for i in range(n):
        if df.iloc[i]['Practice'] == "Alternate_Wetting_Drying":
            water_benefit[i] = rng.uniform(0.70, 0.95)
        else:
            water_benefit[i] = rng.uniform(0.25, 0.50)
            
    soil_health = rng.beta(4, 2, n)
    biodiversity = np.zeros(n)
    for i in range(n):
        if df.iloc[i]['Practice'] == "Cover_Cropping":
            biodiversity[i] = rng.uniform(0.70, 0.90)
        else:
            biodiversity[i] = rng.uniform(0.30, 0.60)
            
    livelihood = rng.beta(5, 2, n)
    co_benefits = (
        water_benefit * 0.25 +
        soil_health * 0.30 +
        biodiversity * 0.25 +
        livelihood * 0.20
    ).round(3)
    df['Water_Benefit_Score'] = water_benefit.round(3)
    df['Soil_Health_Score'] = soil_health.round(3)
    df['Biodiversity_Score'] = biodiversity.round(3)
    df['Livelihood_Impact_Score'] = livelihood.round(3)
    df['Co_Benefits_Score'] = co_benefits
    
    # --- 2f. OVERALL QUALITY SCORE ---
    overall_quality = (
        df['Additionality_Score'] * quality_weights['additionality'] +
        df['Permanence_Quality_Score'] * quality_weights['permanence'] +
        df['Vintage_Quality_Score'] * quality_weights['vintage'] +
        df['Co_Benefits_Score'] * quality_weights['co_benefits'] +
        df['Season_Quality_Score'] * quality_weights['season']
    ).round(3)
    df['Overall_Credit_Quality_Score'] = overall_quality
    
    # --- 2g. QUALITY TIER CLASSIFICATION ---
    quality_tier = np.where(
        overall_quality >= 0.75, "Premium",
        np.where(overall_quality >= 0.55, "Standard", "Basic")
    )
    df['Quality_Tier'] = quality_tier
    
    # ====================================================================
    # SUMMARY
    # ====================================================================
    
    print(f"\n{'='*70}")
    print(f"ENRICHMENT SUMMARY")
    print(f"{'='*70}")
    
    print(f"\nDerived Field - Soil Type Distribution:")
    for soil in SOIL_CATEGORIES:
        count = (df['Soil_Type'] == soil).sum()
        pct = count / len(df) * 100
        print(f"  {soil:10s}: {count:3d} farmers ({pct:5.1f}%)")
    
    print(f"\nCore Metrics (Averages):")
    print(f"  Avg potential credits: {df['Potential_Carbon_Credits_tCO2e'].mean():.2f} tCO2e")
    print(f"  Avg bid price: ₹{df['b_i_Bid_Price_INR_per_tCO2e'].mean():.2f}/tCO2e")
    
    print(f"\nOverall Quality:")
    print(f"  Mean: {df['Overall_Credit_Quality_Score'].mean():.3f}")
    print(f"  Range: {df['Overall_Credit_Quality_Score'].min():.3f} - "
          f"{df['Overall_Credit_Quality_Score'].max():.3f}")
    
    print(f"\nQuality Tier Distribution:")
    for tier in ['Premium', 'Standard', 'Basic']:
        count = (df['Quality_Tier'] == tier).sum()
        pct = count / len(df) * 100
        print(f"  {tier:10s}: {count:3d} farmers ({pct:5.1f}%)")
    
    print(f"\n{'='*70}\n")
    
    return df


# ============================================================================
# STANDALONE USAGE
# ============================================================================

if __name__ == "__main__":
    import sys
    
    print("=" * 70)
    print("VCM DATA ENRICHMENT MODULE")
    print("=" * 70)
    
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
        print(f"\n[+] Loading base data from: {input_file}")
        df_base = pd.read_csv(input_file)
    else:
        print("\n[+] No input file provided - generating sample data")
        print("[+] Usage: python enrich_quality.py <base_data.csv>")
        print("[+] Generating sample data for demonstration...\n")
        
        # Need to call the local version of generate_base_farmer_data
        # from generate_base_data import generate_base_farmer_data 
        # This will fail if not in the same directory, but is correct for logic
        
        # Create a tiny sample df for demonstration (without Soil_Type - it's derived)
        df_base = pd.DataFrame({
            'Farmer_ID': ['F_001'],
            'State': ['Punjab'],
            'Landholding_ha': [2.5],
            'Land_Tenure': ['Owned'],
            'Farmer_Experience_Years': [10],
            'Practice': ['Zero_Tillage'],
            'Area_Eligible_Pct': [0.8],
            'Vintage_Year': [2023],
            'Season': ['Rabi']
        })
        print("[+] Sample 1-farmer data created (Soil_Type will be derived).")

    
    # Enrich with all metrics
    df_enriched = enrich_with_all_metrics(df_base)
    
    # Save if input file was provided
    if len(sys.argv) > 1:
        output_file = input_file.replace('.csv', '_enriched.csv')
        df_enriched.to_csv(output_file, index=False)
        print(f"[+] Fully enriched data saved to: {output_file}")
        print(f"[+] Added {len(df_enriched.columns) - len(df_base.columns)} derived columns")
    else:
        print("[+] Sample enrichment complete!")
        print(f"[+] Final columns: {list(df_enriched.columns)}")