"""
VCM Data Pipeline
=================

Coordinate data generation and enrichment for buyer mechanisms.

Pipeline Flow:
1. generate_base_data.py → Base farmer data (core fields only)
2. enrich_quality.py → Add all derived metrics (costs, credits, quality)
3. [Future enrichments] → Add other derived fields as needed
4. Pass to mechanisms

Author: VCM Research Team
Date: 2024
"""

import pandas as pd
import os
from typing import Optional, List
from generate_base_data import generate_base_farmer_data
# --- MODIFIED LINE ---
from enrich_quality import enrich_with_all_metrics


def create_vcm_dataset(
    n_farmers: int = 250,
    random_seed: int = 42,
    enrichments: Optional[List[str]] = None,
    output_dir: str = './data/vcm/',
    save_intermediate: bool = False
) -> pd.DataFrame:
    """
    Complete VCM data pipeline.
    
    Args:
        n_farmers: Number of farmers
        random_seed: Random seed
        enrichments: List of enrichments to apply
            Options: ['quality']
            Default: ['quality']
        output_dir: Output directory
        save_intermediate: Save intermediate files
    
    Returns:
        Complete enriched DataFrame
    """
    
    if enrichments is None:
        enrichments = ['quality']
    
    print("=" * 70)
    print("VCM DATA PIPELINE")
    print("=" * 70)
    print(f"\nConfiguration:")
    print(f"  Farmers: {n_farmers}")
    print(f"  Seed: {random_seed}")
    print(f"  Enrichments: {', '.join(enrichments)}")
    print(f"  Output: {output_dir}")
    print()
    
    # ====================================================================
    # STEP 1: Generate base data
    # ====================================================================
    
    print("\n" + "=" * 70)
    print("STEP 1: GENERATE BASE DATA")
    print("=" * 70)
    
    df = generate_base_farmer_data(
        n_farmers=n_farmers,
        random_seed=random_seed,
        output_dir=output_dir,
        output_file='base_farmers.csv',
        save_csv=save_intermediate
    )
    
    base_columns = set(df.columns)
    
    # ====================================================================
    # STEP 2: Apply enrichments
    # ====================================================================
    
    if 'quality' in enrichments:
        print("\n" + "=" * 70)
        print("STEP 2: ENRICHMENT (Costs, Credits, Quality)")
        print("=" * 70)
        
        # --- MODIFIED LINE ---
        df = enrich_with_all_metrics(df)
        
        if save_intermediate:
            # Save the intermediate file with *all* derived metrics
            quality_file = os.path.join(output_dir, 'farmers_with_metrics.csv')
            df.to_csv(quality_file, index=False)
            print(f"[+] Enriched data saved to: {quality_file}")
    
    # Future enrichments can be added here
    # if 'diversity' in enrichments:
    #     df = enrich_with_diversity_metrics(df)
    # if 'risk' in enrichments:
    #     df = enrich_with_risk_scores(df)
    
    # ====================================================================
    # STEP 3: Save final dataset
    # ====================================================================
    
    print("\n" + "=" * 70)
    print("STEP 3: SAVE FINAL DATASET")
    print("=" * 70)
    
    final_file = os.path.join(output_dir, 'vcm_farmers_complete.csv')
    df.to_csv(final_file, index=False)
    
    print(f"\n[+] Complete dataset saved to: {final_file}")
    print(f"[+] Total columns: {len(df.columns)}")
    print(f"[+] Base columns: {len(base_columns)}")
    print(f"[+] Enriched columns: {len(df.columns) - len(base_columns)}")
    
    # ====================================================================
    # SUMMARY
    # ====================================================================
    
    print("\n" + "=" * 70)
    print("PIPELINE COMPLETE")
    print("=" * 70)
    
    print(f"\nDataset Info:")
    print(f"  Shape: {df.shape}")
    print(f"  Farmers: {len(df)}")
    print(f"  Features: {len(df.columns)}")
    
    # Check if core metrics were derived
    if 'Potential_Carbon_Credits_tCO2e' in df.columns and 'b_i_Bid_Price_INR_per_tCO2e' in df.columns:
        print(f"\nKey Metrics:")
        print(f"  Total potential credits: {df['Potential_Carbon_Credits_tCO2e'].sum():.2f} tCO2e")
        print(f"  Avg bid price: ₹{df['b_i_Bid_Price_INR_per_tCO2e'].mean():.2f}/tCO2e")
    
    if 'Overall_Credit_Quality_Score' in df.columns:
        print(f"  Avg quality score: {df['Overall_Credit_Quality_Score'].mean():.3f}")
        print(f"\n  Quality Tiers:")
        for tier in ['Premium', 'Standard', 'Basic']:
            count = (df['Quality_Tier'] == tier).sum()
            pct = count / len(df) * 100
            print(f"    {tier}: {count} ({pct:.1f}%)")
    
    print(f"\n{'='*70}")
    print("Dataset ready for buyer mechanisms!")
    print(f"{'='*70}\n")
    
    return df


def load_and_prepare_for_mechanism(
    data_file: str,
    mechanism_type: str
) -> pd.DataFrame:
    """
    Load data and ensure it has required fields for mechanism.
    
    Args:
        data_file: Path to CSV file
        mechanism_type: One of:
            - 'baseline': No special fields needed
            - 'quality': Needs quality scores
            - 'portfolio': Needs quality + diversity fields
    
    Returns:
        DataFrame with required fields
    """
    
    df = pd.read_csv(data_file)
    
    # Check required fields based on mechanism
    if mechanism_type == 'quality':
        required = ['Overall_Credit_Quality_Score']
        missing = [f for f in required if f not in df.columns]
        
        if missing:
            print(f"[!] Warning: Quality mechanism requires {missing}")
            print(f"[+] Auto-enriching with all metrics...")
            # --- MODIFIED LINE ---
            df = enrich_with_all_metrics(df)
    
    elif mechanism_type == 'portfolio':
        required = ['State', 'Practice']
        optional = ['Overall_Credit_Quality_Score']
        
        missing_req = [f for f in required if f not in df.columns]
        missing_opt = [f for f in optional if f not in df.columns]
        
        if missing_req:
            raise ValueError(f"Portfolio mechanism requires fields: {missing_req}")
        
        if missing_opt:
            print(f"[+] Optional fields missing: {missing_opt}")
            print(f"[+] Auto-enriching...")
            # --- MODIFIED LINE ---
            df = enrich_with_all_metrics(df)
    
    return df


# ============================================================================
# COMMAND LINE INTERFACE
# ============================================================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description='VCM Data Pipeline - Generate complete farmer dataset'
    )
    parser.add_argument(
        '--farmers', type=int, default=250,
        help='Number of farmers (default: 250)'
    )
    parser.add_argument(
        '--seed', type=int, default=42,
        help='Random seed (default: 42)'
    )
    parser.add_argument(
        '--enrichments', nargs='+', default=['quality'],
        choices=['quality'],
        help='Enrichments to apply (default: quality)'
    )
    parser.add_argument(
        '--output-dir', type=str, default='./data/vcm/',
        help='Output directory (default: ./data/vcm/)'
    )
    parser.add_argument(
        '--save-intermediate', action='store_true',
        help='Save intermediate files'
    )
    parser.add_argument(
        '--base-only', action='store_true',
        help='Generate only base data (no enrichments)'
    )
    
    args = parser.parse_args()
    
    if args.base_only:
        # Generate only base data
        df = generate_base_farmer_data(
            n_farmers=args.farmers,
            random_seed=args.seed,
            output_dir=args.output_dir,
            output_file='vcm_farmers_base.csv',
            save_csv=True
        )
    else:
        # Full pipeline
        df = create_vcm_dataset(
            n_farmers=args.farmers,
            random_seed=args.seed,
            enrichments=args.enrichments,
            output_dir=args.output_dir,
            save_intermediate=args.save_intermediate
        )
    
    print("\n[✓] Pipeline execution complete!")