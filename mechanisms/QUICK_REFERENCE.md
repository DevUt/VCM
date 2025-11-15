# Buyer Mechanisms Quick Reference Guide

## At a Glance

| Mechanism | When to Use | Key Property | Complexity |
|-----------|-------------|--------------|------------|
| **b00_baseline** | Need simplest solution | Transparent | ★☆☆☆☆ |
| **b01_quality_tiered** | Quality differentiation matters | Tiered pricing | ★★☆☆☆ |
| **b02_portfolio_optimizer** | Multiple objectives & constraints | Multi-dimensional | ★★★★☆ |
| **b03_posted_price_vcg_a** | Want farmer-friendly pricing | Farmer surplus | ★★☆☆☆ |
| **b03_sbba_b** | Need fair-split pricing | Zero profit, 50/50 | ★★★☆☆ |
| **b04_aggregator** | You're an intermediary | Two-sided market | ★★★☆☆ |
| **b05_ausubel** | Need efficiency guarantees | DSIC, Optimal | ★★★★★ |

## Decision Tree

```
START
  │
  ├─ Are you an intermediary? 
  │   └─ YES → b04_aggregator.py
  │
  ├─ Do you need truthful bidding (DSIC)?
  │   ├─ YES, and want fair split → b03_sbba_b.py
  │   └─ YES, and have flexible demand → b05_ausubel.py
  │
  ├─ Do you have complex constraints?
  │   ├─ YES, multiple objectives → b02_portfolio_optimizer.py
  │   └─ YES, quality tiers → b01_quality_tiered.py
  │
  ├─ Do you prioritize farmer welfare?
  │   └─ YES → b03_posted_price_vcg_a.py
  │
  └─ Want simplest solution?
      └─ YES → b00_baseline.py
```

## One-Liner Descriptions

- **b00**: Post a price, buy from everyone willing
- **b01**: Pay more for higher quality credits
- **b02**: Optimize across credits, quality, cost, diversity
- **b03a**: Post a price, farmers keep surplus
- **b03b**: Split surplus 50/50 between buyer and sellers
- **b04**: Buy low from farmers, sell high to market
- **b05**: Dynamic auction with personalized prices

## Required Parameters

### b00_baseline
```python
run_baseline_flat_posted_price(
    data=farmers,           # Required
    posted_price=2700,      # Required
    budget_max=None,        # Optional
    target_credits=None     # Optional
)
```

### b01_quality_tiered
```python
run_quality_tiered_auction(
    data=farmers,           # Required
    tier_config={           # Required
        'Premium': {'price': 3500, 'min_quality': 0.75},
        'Standard': {'price': 2500, 'min_quality': 0.50}
    },
    budget_max=None         # Optional
)
```

### b02_portfolio_optimizer
```python
run_portfolio_optimization_auction(
    data=farmers,                    # Required
    budget_max=800000,               # Required
    target_credits=2500,             # Optional
    min_quality=0.5,                 # Optional
    diversity_constraints={          # Optional
        'min_states': 3,
        'max_per_state': 0.4
    },
    weights={                        # Optional
        'credits': 0.35,
        'quality': 0.40,
        'cost': 0.25
    }
)
```

### b03_posted_price_vcg_a
```python
run_posted_price_vcg(
    data=farmers,           # Required
    posted_price=2700,      # Required
    budget_max=None,        # Optional
    min_quality=0.0         # Optional
)
```

### b03_sbba_b
```python
run_sbba_mechanism(
    data=farmers,              # Required
    buyer_valuation=3500,      # Required (max willing to pay)
    target_credits=2000,       # Optional
    min_quality=0.0            # Optional
)
```

### b04_aggregator
```python
run_aggregator_two_sided_market(
    data=farmers,                    # Required
    market_price=3000,               # Required
    aggregation_cost_per_credit=500, # Optional (default: 500)
    target_margin=0.15,              # Optional (default: 0.15)
    min_quality=0.0,                 # Optional
    budget_max=None                  # Optional
)
```

### b05_ausubel
```python
run_ausubel_ascending_clock(
    data=farmers,                         # Required
    buyer_demand_schedule=[              # Required
        (4000, 500),   # Up to 500 at ₹4000
        (3000, 1500),  # Up to 1500 at ₹3000
        (2000, 3000)   # Up to 3000 at ₹2000
    ],
    min_quality=0.0,                      # Optional
    price_increment=50.0                  # Optional (default: 50)
)
```

## Standard Return Fields

All mechanisms return a dict with:

```python
{
    'success': bool,              # Did mechanism execute?
    'mechanism_name': str,        # Name of mechanism
    'winners': list,              # Farmer IDs selected
    'payments': dict,             # {Farmer_ID: payment_amount}
    'total_cost': float,          # Total procurement cost
    'credits_purchased': float,   # Total credits procured
    'num_sellers': int,           # Number of farmers
    'avg_price': float            # Average ₹/tCO₂e
}
```

## Special Return Fields

### SBBA (b03_sbba_b)
```python
{
    ...standard fields...,
    'clearing_price': float,          # Uniform price for all
    'buyer_surplus': float,           # Buyer's gain
    'seller_surplus': float,          # Total farmer gain
    'surplus_split_buyer': float,     # Buyer's % of surplus
    'surplus_split_seller': float,    # Sellers' % of surplus
    'intermediary_profit': float,     # Always 0.0 (SBBA property)
    'properties': {
        'dsic': True,
        'budget_balanced': True,
        'fair_split': bool
    }
}
```

### Portfolio Optimizer (b02)
```python
{
    ...standard fields...,
    'diversity_metrics': {
        'num_states': int,
        'num_practices': int,
        'state_distribution': dict,
        'practice_distribution': dict,
        'avg_quality': float
    },
    'constraints_met': {
        'budget': bool,
        'credits': bool,
        'min_states': bool,
        'min_practices': bool
    }
}
```

### Ausubel (b05)
```python
{
    ...standard fields...,
    'buyer_surplus': float,
    'seller_surplus': float,
    'clinch_details': {
        'num_clinch_events': int,
        'clinch_history': list,
        'total_clinched_credits': float
    },
    'properties': {
        'dsic': True,
        'efficient': True,
        'personalized_pricing': True
    }
}
```

## Common Patterns

### Pattern 1: Simple Procurement
```python
# Just buy credits at a fixed price
from mechanisms.b00_baseline import run_baseline_flat_posted_price

result = run_baseline_flat_posted_price(farmers, posted_price=2700)
print(f"Bought {result['credits_purchased']} credits for ₹{result['total_cost']:,}")
```

### Pattern 2: Quality-Conscious Buyer
```python
# Pay premium for high-quality credits
from mechanisms.b01_quality_tiered import run_quality_tiered_auction

result = run_quality_tiered_auction(
    farmers,
    tier_config={
        'Premium': {'price': 3500, 'min_quality': 0.75},
        'Standard': {'price': 2500, 'min_quality': 0.50}
    }
)
print(f"Average quality: {result['avg_quality']:.2f}")
```

### Pattern 3: Constrained Optimization
```python
# Meet target within budget with quality/diversity requirements
from mechanisms.b02_portfolio_optimizer import run_portfolio_optimization_auction

result = run_portfolio_optimization_auction(
    farmers,
    budget_max=800000,
    target_credits=2500,
    min_quality=0.6,
    diversity_constraints={'min_states': 3}
)
print(f"Constraints met: {all(result['constraints_met'].values())}")
```

### Pattern 4: Fair Pricing
```python
# Ensure fair split of surplus
from mechanisms.b03_sbba_b import run_sbba_mechanism

result = run_sbba_mechanism(farmers, buyer_valuation=3500)
print(f"Buyer: {result['surplus_split_buyer']:.0%}, "
      f"Sellers: {result['surplus_split_seller']:.0%}")
```

## Performance Comparison

Based on typical 100-farmer dataset:

| Mechanism | Runtime | Memory | Scalability |
|-----------|---------|--------|-------------|
| b00 | <0.01s | Low | Excellent |
| b01 | <0.01s | Low | Excellent |
| b02 | <0.1s | Medium | Good (greedy) |
| b03a | <0.01s | Low | Excellent |
| b03b | <0.01s | Low | Excellent |
| b04 | <0.01s | Low | Excellent |
| b05 | ~0.5s | Medium | Good (O(n log n)) |

## Tips & Best Practices

1. **Start Simple**: Use b00_baseline for MVP/prototyping
2. **Add Complexity Gradually**: Move to b01/b02 as needs grow
3. **Use SBBA for Cooperatives**: When fairness is critical
4. **Use Ausubel for Large Scale**: When you need efficiency guarantees
5. **Test Multiple Mechanisms**: Compare results before production
6. **Validate Constraints**: Check `constraints_met` in results
7. **Monitor Participation**: Low participation? Adjust prices/constraints

## Common Mistakes to Avoid

❌ **Don't** use complex mechanisms when simple ones suffice  
❌ **Don't** ignore the `success` field in results  
❌ **Don't** forget to handle edge cases (zero farmers willing)  
❌ **Don't** use SBBA if you need budget-balance (use b03b)  
❌ **Don't** use Ausubel for simple single-price scenarios  

✅ **Do** start with baseline and add complexity as needed  
✅ **Do** check `constraints_met` for portfolio optimizer  
✅ **Do** test with small datasets first  
✅ **Do** validate farmer data quality before running  
✅ **Do** compare multiple mechanisms on your data  

---

**Quick Start**: Copy any mechanism file, import it, and call the main function with your farmer DataFrame!
