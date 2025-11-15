

# Buyer Mechanisms for Voluntary Carbon Markets (VCM)

This directory contains clean, well-documented implementations of buyer mechanisms for carbon credit procurement in voluntary carbon markets.

## Overview

Each mechanism file is standalone and implements a specific buyer type with different objectives and constraints. All mechanisms operate on farmer data and return standardized results dictionaries.

---

## Mechanism Files

### **b00_baseline.py** - Naive Flat Posted Price
**Baseline mechanism (Project Developer Style)**

- **Type**: No optimization baseline
- **Mechanism**: Announce single price P₀, accept all farmers willing to sell
- **Key Feature**: Simplest possible - no strategic considerations
- **Use Case**: Project developers, simple procurement programs
- **Properties**: Transparent, easy to understand, no optimization

---

### **b01_quality_tiered.py** - Quality-Tiered Auction
**Type 5: Quality-Differentiated Buyer**

- **Mechanism**: Multi-tier pricing based on credit quality
- **Key Feature**: Different prices for Premium/Standard/Basic quality tiers
- **Use Case**: Corporate buyers with ESG requirements, brand-conscious buyers
- **Properties**: Simple tier structure, encourages quality improvement, no gaming

**Example Tier Structure:**
```python
tier_config = {
    'Premium': {'price': 3500, 'min_quality': 0.75},
    'Standard': {'price': 2500, 'min_quality': 0.50},
    'Basic': {'price': 1500, 'min_quality': 0.25}
}
```

---

### **b02_portfolio_optimizer.py** - Portfolio Optimization
**Type 6: Multi-Dimensional Portfolio Optimizer**

- **Mechanism**: Multi-objective optimization (credits, quality, cost, diversity)
- **Key Feature**: Handles complex constraint sets (budget, quality, geographic diversity)
- **Use Case**: Institutional buyers, World Bank, climate funds, ESG portfolios
- **Properties**: Balanced multiple objectives, transparent weighting, diversification

**Optimization Objectives:**
- Credit quantity maximization
- Quality score maximization
- Cost minimization
- Geographic/practice diversity

**Constraints Supported:**
- Budget limits
- Minimum quality thresholds
- Minimum number of states/practices
- Maximum concentration per state/practice

---

### **b03_posted_price_vcg_a.py** - Posted-Price VCG
**Type 4: Price-Taking Buyer (Farmer-Friendly)**

- **Mechanism**: Posted uniform price, accept all willing farmers
- **Key Feature**: Generates farmer surplus (farmers with cost < price gain)
- **Use Case**: Development-focused buyers, NGOs, impact investors
- **Properties**: Simple, transparent, no strategic gaming, individual rationality

**Farmer Surplus:**
For each farmer: `Surplus = (Posted_Price - Farmer_Bid) × Credits`

---

### **b03_sbba_b.py** - Strongly Budget-Balanced Auction (SBBA)
**Community P2P Buyer (Fair-Split Pricing)**

- **Mechanism**: Clearing price at midpoint between buyer valuation and marginal seller
- **Key Feature**: Zero intermediary profit, 50/50 surplus split
- **Use Case**: Fair trade organizations, agricultural cooperatives, community projects
- **Properties**: DSIC, IR, Strongly Budget-Balanced, Fair

**Clearing Price Formula:**
```
P_clearing = (Buyer_Valuation + First_Excluded_Seller_Bid) / 2
```

**Key Property:**
- Buyer Surplus ≈ Seller Surplus (approximately 50/50 split)
- Intermediary Profit = 0 (strongly budget-balanced)

---

### **b04_aggregator.py** - Aggregator Two-Sided Market
**Type 7: Intermediary/Aggregator Buyer**

- **Mechanism**: Two-sided market (buy from farmers, sell to end buyers)
- **Key Feature**: Explicit margin and aggregation costs
- **Use Case**: Carbon credit aggregators, MRV service providers, platforms
- **Properties**: Two-sided structure, transparent pricing, market access for farmers

**Pricing Structure:**
```
Procurement_Price = Market_Price × (1 - Margin) - Aggregation_Cost
Aggregator_Profit = Market_Revenue - Procurement_Cost - Aggregation_Costs
```

---

### **b05_ausubel.py** - Ausubel Ascending Clock Auction
**Large-Scale P2P Buyer (Dynamic Pricing)**

- **Mechanism**: Ascending clock auction with clinching
- **Key Feature**: Personalized pricing, efficient allocation, no demand reduction
- **Use Case**: Large enterprises, portfolio buyers with flexible demand schedules
- **Properties**: DSIC, Efficient, IR, Personalized pricing

**Mechanism Details:**
1. Price clock starts low and ascends
2. Sellers exit when price exceeds their cost
3. When Demand > Supply, active sellers "clinch" quantities
4. Each seller paid the price at which they clinched
5. Achieves optimal allocation

**Advantages:**
- Truth-telling is dominant strategy
- No strategic demand reduction (vs sealed-bid)
- Efficient for multi-unit procurement
- Suitable for complex buyer demand curves

---

## Common Data Format

All mechanisms expect a pandas DataFrame with these columns:

**Required:**
- `Farmer_ID`: Unique farmer identifier
- `b_i_Bid_Price_INR_per_tCO2e`: Farmer's minimum acceptable price (₹/tCO₂e)
- `Potential_Carbon_Credits_tCO2e`: Credits available from farmer

**Optional:**
- `Overall_Credit_Quality_Score`: Quality score (0-1 scale)
- `State`: Geographic location (for diversity)
- `Practice`: Carbon sequestration practice (for diversity)
- `Vintage_Year`: Credit vintage year

---

## Common Return Format

All mechanisms return a dictionary with:

**Standard Fields:**
- `mechanism_name`: Name of mechanism
- `success`: Boolean indicating if mechanism executed successfully
- `winners`: List of winning Farmer_IDs
- `payments`: Dict {Farmer_ID: payment_amount}
- `total_cost`: Total procurement cost
- `credits_purchased`: Total credits procured
- `num_sellers`: Number of participating farmers
- `avg_price`: Average price per credit

**Mechanism-Specific Fields:**
- `buyer_surplus`: Buyer's economic surplus (where applicable)
- `seller_surplus`: Total farmer surplus (where applicable)
- `properties`: Dict of mechanism properties (DSIC, IR, etc.)
- Additional fields specific to each mechanism

---

## Usage Examples

### Basic Usage

```python
import pandas as pd
from mechanisms.b00_baseline import run_baseline_flat_posted_price

# Load farmer data
farmers = pd.read_csv('farmer_data.csv')

# Run baseline mechanism
result = run_baseline_flat_posted_price(
    data=farmers,
    posted_price=2700,
    budget_max=500000
)

if result['success']:
    print(f"Credits purchased: {result['credits_purchased']}")
    print(f"Total cost: ₹{result['total_cost']:,}")
    print(f"Farmers helped: {result['num_sellers']}")
```

### Portfolio Optimization Example

```python
from mechanisms.b02_portfolio_optimizer import run_portfolio_optimization_auction

result = run_portfolio_optimization_auction(
    data=farmers,
    budget_max=800000,
    target_credits=2500,
    min_quality=0.5,
    diversity_constraints={
        'min_states': 3,
        'min_practices': 2,
        'max_per_state': 0.40
    },
    weights={
        'credits': 0.35,
        'quality': 0.40,
        'cost': 0.25
    }
)
```

### SBBA Fair-Split Example

```python
from mechanisms.b03_sbba_b import run_sbba_mechanism

result = run_sbba_mechanism(
    data=farmers,
    buyer_valuation=3500,
    target_credits=2000
)

print(f"Clearing price: ₹{result['clearing_price']}")
print(f"Surplus split: {result['surplus_split_buyer']:.0%} buyer / "
      f"{result['surplus_split_seller']:.0%} sellers")
```

---

## Mechanism Comparison

| Mechanism | Complexity | DSIC | Budget-Balanced | Main Use Case |
|-----------|------------|------|-----------------|---------------|
| Baseline | Very Low | No | N/A | Simple projects |
| Quality-Tiered | Low | No | N/A | ESG buyers |
| Portfolio Optimizer | High | No | N/A | Institutional buyers |
| Posted-Price VCG | Low | No | No | Development orgs |
| SBBA | Medium | Yes | Yes (Strong) | Cooperatives |
| Aggregator | Medium | No | N/A | Intermediaries |
| Ausubel | High | Yes | No | Large enterprises |

**Legend:**
- **DSIC**: Dominant Strategy Incentive Compatible (truth-telling optimal)
- **Budget-Balanced**: No intermediary profit/loss

---

## Key Insights

### When to Use Each Mechanism

**Baseline (b00)**: Use when simplicity is paramount and you want a transparent, easily understood process

**Quality-Tiered (b01)**: Use when credit quality matters and you want to incentivize quality improvements

**Portfolio Optimizer (b02)**: Use when you have multiple competing objectives and complex constraints

**Posted-Price VCG (b03a)**: Use when farmer welfare is important and you want to generate farmer surplus

**SBBA (b03b)**: Use when fairness is critical and you want zero intermediary profit with equal surplus split

**Aggregator (b04)**: Use when you're an intermediary connecting farmers to end buyers

**Ausubel (b05)**: Use when you have flexible demand, need efficiency guarantees, and want truthful bidding

---

## References

- **SBBA**: Wurman, Walsh, and Wellman (1998) - "Flexible Double Auctions for Electronic Commerce"
- **Ausubel**: Ausubel (2004) - "An Efficient Ascending-Bid Auction for Multiple Objects"
- **VCG**: Vickrey (1961), Clarke (1971), Groves (1973) - Classic mechanism design papers

---

## File Structure

```
mechanisms/
├── README.md (this file)
├── b00_baseline.py
├── b01_quality_tiered.py
├── b02_portfolio_optimizer.py
├── b03_posted_price_vcg_a.py
├── b03_sbba_b.py
├── b04_aggregator.py
└── b05_ausubel.py
```

---

## Contact

For questions or improvements, please refer to the main project documentation.

**Author**: VCM Research Team  
**Date**: 2024

---
