# VCM Data Generation Module

Clean, modular data generation system for buyer mechanisms.

## Philosophy

**Separation of Concerns:**
1. **Base Data** (`generate_base_data.py`) - Core farmer attributes only
2. **Enrichment Modules** (`enrich_*.py`) - Derived metrics as needed
3. **Pipeline** (`data_pipeline.py`) - Coordinates generation + enrichment
4. **Mechanisms** - Use enriched data as required

**No Buyer Data Needed:** All buyer mechanisms work with farmer data only. Buyers are defined by their mechanism parameters, not separate datasets.

---

## File Structure

```
data/
├── README.md (this file)
├── generate_base_data.py      # Base farmer data generation
├── enrich_quality.py           # Quality score enrichment
├── data_pipeline.py            # Pipeline coordinator
└── vcm/                        # Output directory (created automatically)
    ├── base_farmers.csv        # Base data only
    ├── farmers_with_quality.csv
    └── vcm_farmers_complete.csv  # Full enriched dataset
```

---

## Quick Start

### Option 1: Complete Pipeline (Recommended)

```bash
# Generate complete dataset with all enrichments
python data_pipeline.py --farmers 250 --seed 42

# Output: ./data/vcm/vcm_farmers_complete.csv
```

### Option 2: Base Data Only

```bash
# Just base fields, no derived metrics
python data_pipeline.py --base-only --farmers 250

# Or directly:
python generate_base_data.py --farmers 250

# Output: ./data/vcm/base_farmers.csv
```

### Option 3: Custom Enrichments

```bash
# Base + specific enrichments
python data_pipeline.py --farmers 250 --enrichments quality

# Save intermediate files
python data_pipeline.py --farmers 250 --save-intermediate
```

---

## Data Schema

### Base Fields (generate_base_data.py)

**Required for ALL mechanisms:**

```python
# Identifiers
'Farmer_ID'                             # F_001, F_002, ...

# Core Pricing (needed by all mechanisms)
'b_i_Bid_Price_INR_per_tCO2e'          # Farmer's minimum price
'Potential_Carbon_Credits_tCO2e'        # Total credits available
'Cost_per_Credit_INR_per_tCO2e'        # Farmer's cost

# Location (needed for portfolio diversity)
'State'                                 # Geographic state
'District_ID'                           # District within state

# Practice (needed for portfolio diversity)
'Practice'                              # Agricultural practice

# Other base fields (25+ fields total)
```

### Quality Enrichment (enrich_quality.py)

**Added by quality enrichment:**

```python
# Quality Dimensions
'Additionality_Score'                   # 0-1 scale
'Permanence_Quality_Score'              # 0-1 scale
'Vintage_Quality_Score'                 # 0-1 scale
'Co_Benefits_Score'                     # 0-1 scale
'Season_Quality_Score'                  # 0-1 scale

# Overall Quality
'Overall_Credit_Quality_Score'          # 0-1 weighted average
'Quality_Tier'                          # Premium/Standard/Basic
```

**Used by:**
- `b01_quality_tiered.py` (requires quality tier)
- `b02_portfolio_optimizer.py` (optional quality weighting)

---

## Usage with Mechanisms

### Baseline Mechanism (No Enrichment Needed)

```python
from generate_base_data import generate_base_farmer_data
from mechanisms.b00_baseline import run_baseline_flat_posted_price

# Generate base data
df = generate_base_farmer_data(n_farmers=100, save_csv=False)

# Run mechanism (only needs base fields)
result = run_baseline_flat_posted_price(df, posted_price=2700)
```

### Quality-Tiered Mechanism (Needs Quality Enrichment)

```python
from data_pipeline import create_vcm_dataset
from mechanisms.b01_quality_tiered import run_quality_tiered_auction

# Generate with quality enrichment
df = create_vcm_dataset(n_farmers=100, enrichments=['quality'])

# Run mechanism
result = run_quality_tiered_auction(
    df,
    tier_config={
        'Premium': {'price': 3500, 'min_quality': 0.75},
        'Standard': {'price': 2500, 'min_quality': 0.55}
    }
)
```

### Portfolio Optimizer (Needs Quality + Diversity)

```python
from data_pipeline import create_vcm_dataset
from mechanisms.b02_portfolio_optimizer import run_portfolio_optimization_auction

# Generate complete dataset
df = create_vcm_dataset(n_farmers=150, enrichments=['quality'])

# Run mechanism
result = run_portfolio_optimization_auction(
    df,
    budget_max=800000,
    target_credits=2500,
    diversity_constraints={'min_states': 3},
    weights={'credits': 0.4, 'quality': 0.3, 'cost': 0.3}
)
```

---

## Mechanism Requirements

| Mechanism | Base Data | Quality | Other |
|-----------|-----------|---------|-------|
| b00_baseline | ✓ | - | - |
| b01_quality_tiered | ✓ | ✓ | - |
| b02_portfolio_optimizer | ✓ | Optional | State, Practice |
| b03_posted_price_vcg | ✓ | - | - |
| b03_sbba | ✓ | - | - |
| b04_aggregator | ✓ | - | - |
| b05_ausubel | ✓ | - | - |

**Legend:**
- ✓ Required
- Optional: Adds functionality but not required
- -: Not needed

---

## No Buyer Data Required

**Q: Do mechanisms need buyer datasets?**  
**A: No!** Buyers are defined by mechanism parameters, not separate data.

**Examples:**

```python
# Baseline buyer
# Buyer = "project developer with posted price"
run_baseline(data, posted_price=2700)

# SBBA buyer  
# Buyer = "cooperative with max willingness to pay"
run_sbba(data, buyer_valuation=3500)

# Ausubel buyer
# Buyer = "enterprise with demand schedule"
run_ausubel(data, buyer_demand_schedule=[
    (4000, 500),
    (3000, 1500),
    (2000, 3000)
])

# Aggregator
# Buyer = "intermediary with market parameters"
run_aggregator(data, market_price=3000, target_margin=0.15)
```

The buyer's characteristics are captured in the mechanism parameters, not in a separate dataset.

---

## Advanced Usage

### Custom Quality Weights

```python
from enrich_quality import enrich_with_quality_scores

# Custom weights for quality dimensions
custom_weights = {
    'additionality': 0.40,   # Emphasize additionality
    'permanence': 0.30,
    'vintage': 0.10,
    'co_benefits': 0.10,
    'season': 0.10
}

df_enriched = enrich_with_quality_scores(
    df_base, 
    quality_weights=custom_weights
)
```

### Standalone Enrichment

```python
# Already have base data, just add quality
import pandas as pd
from enrich_quality import enrich_with_quality_scores

df_base = pd.read_csv('my_base_data.csv')
df_quality = enrich_with_quality_scores(df_base)
df_quality.to_csv('my_enriched_data.csv', index=False)
```

### Loading and Auto-Enriching

```python
from data_pipeline import load_and_prepare_for_mechanism

# Auto-enrich if needed for mechanism type
df = load_and_prepare_for_mechanism(
    'my_data.csv',
    mechanism_type='quality'  # or 'portfolio' or 'baseline'
)
```

---

## Design Rationale

### Why Separate Base and Enriched?

1. **Modularity**: Base data is universal, enrichments are optional
2. **Clarity**: Clear what's raw data vs. derived metrics
3. **Flexibility**: Add/remove enrichments as needed
4. **Performance**: Only compute what you need

### Why No Derived Fields in Base Data?

The original `generate_data_vcm_aligned.py` mixed:
- Raw data (landholding, soil type, etc.)
- Derived metrics (quality scores, additionality, etc.)

Problems:
- Hard to understand what's fundamental vs. calculated
- Quality logic buried in data generation
- Can't easily change quality formulas
- Mechanisms forced to use specific quality definitions

Solution:
- Base data = What farmers **ARE**
- Enrichments = What we **ASSESS** about them
- Mechanisms = What buyers **DO** with the data

### Why No Buyer Generation?

Buyer characteristics are captured by mechanism parameters:

**Buyer Types:**
- Price-taker → `posted_price` parameter
- Quality-conscious → `tier_config` parameter
- Portfolio manager → `diversity_constraints` + `weights`
- Fair-trade coop → `buyer_valuation` (SBBA)
- Large enterprise → `demand_schedule` (Ausubel)
- Intermediary → `market_price` + `margin` (Aggregator)

No need for separate buyer datasets.

---

## Command Line Options

### generate_base_data.py

```bash
python generate_base_data.py --help

Options:
  --farmers N          Number of farmers (default: 250)
  --seed N             Random seed (default: 42)
  --output-dir PATH    Output directory (default: ./data/vcm/)
  --output-file FILE   Output filename
  --no-save            Don't save CSV, just print summary
```

### enrich_quality.py

```bash
# Enrich existing base data
python enrich_quality.py path/to/base_data.csv

# Output: base_data_quality_enriched.csv
```

### data_pipeline.py

```bash
python data_pipeline.py --help

Options:
  --farmers N          Number of farmers (default: 250)
  --seed N             Random seed (default: 42)
  --enrichments LIST   Enrichments to apply (default: quality)
  --output-dir PATH    Output directory
  --save-intermediate  Save intermediate files
  --base-only          Generate only base data
```

---

## Examples

### Generate Multiple Datasets

```bash
# Small dataset for testing
python data_pipeline.py --farmers 50 --seed 1 --output-dir ./data/test/

# Medium dataset for development
python data_pipeline.py --farmers 250 --seed 42 --output-dir ./data/dev/

# Large dataset for production
python data_pipeline.py --farmers 1000 --seed 123 --output-dir ./data/prod/
```

### Different Random Seeds

```bash
# Generate 3 datasets with different seeds
python data_pipeline.py --farmers 200 --seed 42 --output-dir ./data/run1/
python data_pipeline.py --farmers 200 --seed 43 --output-dir ./data/run2/
python data_pipeline.py --farmers 200 --seed 44 --output-dir ./data/run3/
```

---

## Data Quality Checks

The pipeline includes automatic validation:

✓ **Base Data:**
- No missing values in required fields
- Reasonable ranges for prices and credits
- Valid categorical values

✓ **Quality Enrichment:**
- All scores between 0-1
- Quality tier assignments valid
- Weight normalization

✓ **Output:**
- Summary statistics printed
- Distribution checks
- Data shape validation

---

## Extending the System

### Adding New Enrichments

```python
# Create enrich_myfeature.py

def enrich_with_myfeature(df: pd.DataFrame) -> pd.DataFrame:
    """Add my custom derived fields."""
    df = df.copy()
    
    # Calculate derived fields
    df['My_Score'] = ...
    
    return df
```

Then update `data_pipeline.py`:

```python
from enrich_myfeature import enrich_with_myfeature

if 'myfeature' in enrichments:
    df = enrich_with_myfeature(df)
```

---

## Summary

✅ **Base data** = Core fields only  
✅ **Enrichments** = Derived metrics  
✅ **Pipeline** = Coordinates everything  
✅ **No buyer data** = Buyers defined by mechanism params  
✅ **Modular** = Use only what you need  

**Start here:**
```bash
python data_pipeline.py
```

**Output:** `./data/vcm/vcm_farmers_complete.csv`

**Then:** Pass to any buyer mechanism!

---

## Troubleshooting

**Q: Mechanism says "missing required fields"**  
A: Use `load_and_prepare_for_mechanism()` to auto-enrich

**Q: Quality scores seem wrong**  
A: Check `enrich_quality.py` - customize `quality_weights` if needed

**Q: Need different farmer characteristics**  
A: Modify `generate_base_data.py` - add new base fields

**Q: Want to compare mechanisms**  
A: Generate once, use same dataset for all mechanisms

---

For mechanism usage, see: `../mechanisms/README.md`

For quick reference: `../QUICK_REFERENCE.md`
