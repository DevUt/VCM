"""
VCM Base Data Generator - Core Fields Only
==========================================

Generates minimal farmer dataset with only BASE fields.
No derived metrics, no quality scores - just raw data.

Derived fields (costs, credits, quality scores) will
be calculated by enrichment modules.

Philosophy:
- This file: Pure data generation (what farmers ARE)
- Enrichment modules: Derived calculations
"""

import numpy as np
import pandas as pd
import os
from typing import Optional

# Configuration
DEFAULT_N_FARMERS = 250
DEFAULT_SEED = 42
DEFAULT_OUTPUT_DIR = './data/vcm/'
DEFAULT_OUTPUT_FILE = 'vcm_base_farmers.csv'


def generate_base_farmer_data(
    n_farmers: int = DEFAULT_N_FARMERS,
    random_seed: int = DEFAULT_SEED,
    output_dir: Optional[str] = None,
    output_file: Optional[str] = None,
    save_csv: bool = True
) -> pd.DataFrame:
    """
    Generate base farmer data with ONLY core, raw fields.
    
    No derived metrics - those come from enrichment modules.
    
    Args:
        n_farmers: Number of farmers to generate
        random_seed: Random seed for reproducibility
        output_dir: Directory to save CSV (if save_csv=True)
        output_file: Filename for CSV
        save_csv: Whether to save to CSV
    
    Returns:
        DataFrame with 10 base farmer data columns.
    """
    
    rng = np.random.default_rng(random_seed)
    
    print(f"[+] Generating base data for {n_farmers} farmers...")
    print(f"[+] Random seed: {random_seed}")
    
    # ====================================================================
    # 1. IDENTIFIERS
    # ====================================================================
    
    farmer_id = np.array([f'F_{i:03d}' for i in range(1, n_farmers + 1)])
    
    # ====================================================================
    # 2. LOCATION
    # ====================================================================
    
    states = np.array([
        "Punjab", "Bihar", "Uttar Pradesh", 
        "Madhya Pradesh", "Rajasthan", "Maharashtra",
        "Karnataka", "Tamil Nadu", "Gujarat"
    ])
    p_states = np.array([
        0.0117,  # Punjab
        0.1753,  # Bihar
        0.2544,  # Uttar Pradesh
        0.1068,  # Madhya Pradesh
        0.0818,  # Rajasthan
        0.1571,  # Maharashtra
        0.0927,  # Karnataka
        0.0634,  # Tamil Nadu
        0.0568   # Gujarat
    ])
    state = rng.choice(states, size=n_farmers, p=p_states)
    
    # NOTE: Soil_Type is now a derived field (function of State)
    # and will be calculated in enrich_quality.py
    
    # ====================================================================
    # 3. FARM CHARACTERISTICS
    # ====================================================================
    
    landholding_ha = rng.gamma(shape=2.2, scale=0.5, size=n_farmers)
    landholding_ha = np.clip(landholding_ha, 0.1, 8.0).round(2)
    
    land_tenure = rng.choice(
        ["Owned", "Leased", "Mixed"],
        size=n_farmers,
        p=[0.65, 0.25, 0.10]
    )
    
    farmer_experience_years = rng.integers(1, 35, n_farmers)
    
    # ====================================================================
    # 4. PRACTICE
    # ====================================================================
    
    practices = np.array([
        "Zero_Tillage", "Alternate_Wetting_Drying", 
        "Cover_Cropping", "Biochar_Application",
        "Conservation_Tillage"
    ])
    practice = rng.choice(practices, size=n_farmers)
    
    # Area eligible for practice (% of total landholding)
    area_eligible_pct = rng.uniform(0.5, 1.0, n_farmers).round(2)
    
    # ====================================================================
    # 5. TEMPORAL
    # ====================================================================
    
    vintage_year = rng.integers(2020, 2025, n_farmers)
    
    season = rng.choice(
        ["Kharif", "Rabi", "Zaid"],  # Monsoon, Winter, Summer
        size=n_farmers,
        p=[0.45, 0.45, 0.10]
    )
    
    # ====================================================================
    # ASSEMBLE DATAFRAME (BASE FIELDS ONLY)
    # ====================================================================
    
    print("[+] Assembling base farmer dataset (raw fields only)...")
    
    df = pd.DataFrame({
        # --- 9 BASE FIELDS (Soil_Type moved to enrichment) ---
        'Farmer_ID': farmer_id,
        'State': state,
        'Landholding_ha': landholding_ha,
        'Land_Tenure': land_tenure,
        'Farmer_Experience_Years': farmer_experience_years,
        'Practice': practice,
        'Area_Eligible_Pct': area_eligible_pct,
        'Vintage_Year': vintage_year,
        'Season': season,
    })
    
    # ====================================================================
    # SAVE TO CSV
    # ====================================================================
    
    if save_csv:
        if output_dir is None:
            output_dir = DEFAULT_OUTPUT_DIR
        if output_file is None:
            output_file = DEFAULT_OUTPUT_FILE
            
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, output_file)
        df.to_csv(output_path, index=False)
        print(f"[+] Base data saved to: {output_path}")
    
    # ====================================================================
    # SUMMARY STATISTICS
    # ====================================================================
    
    print(f"\n{'='*70}")
    print(f"BASE DATA SUMMARY (RAW FIELDS)")
    print(f"{'='*70}")
    print(f"\nFarmers: {len(df)}")
    print(f"Columns: {len(df.columns)}")
    print(f"Avg Landholding: {df['Landholding_ha'].mean():.2f} ha")
    print(f"Avg Experience: {df['Farmer_Experience_Years'].mean():.1f} yrs")
    print(f"\nState Distribution:")
    print(df['State'].value_counts().head(3))
    print(f"\nPractice Distribution:")
    print(df['Practice'].value_counts().head(3))
    print(f"\n{'='*70}")
    print(f"NOTE: This is BASE data only. Run enrichment modules")
    print(f"      to calculate costs, credits, and quality scores.")
    print(f"{'='*70}\n")
    
    return df


# ============================================================================
# COMMAND LINE INTERFACE
# ============================================================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Generate base farmer data for VCM mechanisms'
    )
    parser.add_argument(
        '--farmers', type=int, default=DEFAULT_N_FARMERS,
        help=f'Number of farmers (default: {DEFAULT_N_FARMERS})'
    )
    parser.add_argument(
        '--seed', type=int, default=DEFAULT_SEED,
        help=f'Random seed (default: {DEFAULT_SEED})'
    )
    parser.add_argument(
        '--output-dir', type=str, default=DEFAULT_OUTPUT_DIR,
        help=f'Output directory (default: {DEFAULT_OUTPUT_DIR})'
    )
    parser.add_argument(
        '--output-file', type=str, default=DEFAULT_OUTPUT_FILE,
        help=f'Output filename (default: {DEFAULT_OUTPUT_FILE})'
    )
    parser.add_argument(
        '--no-save', action='store_true',
        help='Do not save to CSV (just print summary)'
    )
    
    args = parser.parse_args()
    
    df = generate_base_farmer_data(
        n_farmers=args.farmers,
        random_seed=args.seed,
        output_dir=args.output_dir,
        output_file=args.output_file,
        save_csv=not args.no_save
    )
    
    print("[+] Base data generation complete!")