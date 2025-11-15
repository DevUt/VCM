# VCM Mechanism Analysis Results

## Quick Navigation

### 📊 Start Here
- **[ANALYSIS_INSIGHTS.md](ANALYSIS_INSIGHTS.md)** - Comprehensive insights document (8 sections)
  - Mechanism performance overview
  - Detailed analysis for each mechanism
  - Trade-off analysis
  - Selection guide
  - Practical recommendations

### 📈 Data Files

**Mechanism Results:**
- `b00_baseline_results.csv` - 9 scenarios
- `b01_quality_tiered_results.csv` - 5 configurations
- `b02_portfolio_results.csv` - 3 weight configs
- `b03a_posted_vcg_results.csv` - 36 scenarios
- `b03b_sbba_results.csv` - 12 scenarios

**Summary Files:**
- `mechanism_summary.csv` - Quick comparison table
- `performance_comparison.csv` - Detailed metrics

### 🎨 Visualizations (plots/)

**Baseline Mechanism (2 plots):**
- `b00_credits_vs_price.png` - Shows linear relationship
- `b00_participation_vs_price.png` - Participation dynamics

**Quality-Tiered Mechanism (3 plots):**
- `b01_credits_by_config.png` - Configuration comparison
- `b01_quality_by_config.png` - Quality outcomes
- `b01_tier_distribution.png` - Premium/Standard/Basic breakdown

**Portfolio Optimizer (1 plot):**
- `b02_performance_comparison.png` - Weight configuration impact

**Posted-Price VCG (2 plots):**
- `b03a_credits_vs_price_by_quality.png` - Quality filtering impact
- `b03a_farmer_surplus.png` - Welfare analysis

**SBBA Mechanism (2 plots):**
- `b03b_clearing_price_dynamics.png` - Price discovery
- `b03b_surplus_fairness.png` - Fairness visualization

**Cross-Mechanism Comparison (3 plots):**
- `performance_comparison_all_mechanisms.png` - 4-panel comparison
- `efficiency_frontier.png` - Cost vs Credits scatter
- `performance_radar.png` - Multi-dimensional comparison

---

## Key Findings at a Glance

| Objective | Best Mechanism | Key Metric |
|-----------|---------------|------------|
| 🏆 Most Credits | Quality-Tiered | 233.18 tCO2e avg |
| 💰 Best Efficiency | Portfolio | ₹2,046/tCO2e |
| 👥 Most Participation | SBBA | 52.6% |
| 💚 Farmer Welfare | Posted-VCG | ₹146,697 surplus |
| ⚡ Simplest | Baseline | Easy to implement |

---

## Quick Decision Guide

**Small Projects (<100 farmers):**
→ Use `b00_baseline.py` with posted price ₹2,800-₹3,200

**Corporate ESG Programs:**
→ Use `b01_quality_tiered.py` with 3-tier pricing

**Cooperatives/Fair Trade:**
→ Use `b03b_sbba.py` for transparent fairness

**Institutional Buyers:**
→ Use `b02_portfolio_optimizer.py` for best efficiency

**Impact Investors:**
→ Use `b03a_posted_price_vcg.py` for farmer surplus

---

## Reproduction

To rerun the analysis:

```bash
cd ../analysis
python3 run_all_analyses.py
python3 create_performance_comparison.py
```

Results will be regenerated in this directory.

---

**Analysis Date:** November 15, 2024  
**Dataset:** 250 farmers, 383.03 tCO2e  
**Total Scenarios Tested:** 65  
**Output Files:** 23 (7 CSVs + 13 plots + 3 docs)
