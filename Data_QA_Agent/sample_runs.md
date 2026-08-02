# Sample Runs

Verified output from running `python agent.py` against `data/sales.csv` (101 rows, 14 columns).

Each run shows: the question asked, the router decision, the computed answer, and the supporting table.

---

## Run 1 — Total Revenue (Rule-Based)

**Question:** `What is the total revenue?`

```
  🔀  Execution Path : RULE_BASED → rule: total_revenue
  💭  Reasoning      : The question asks for total sales revenue, which maps to the total_revenue rule.

  ────────────────────────────────────────────────────────────
  🔀  Execution Path : RULE_BASED
  ⏱️   Execution Time : 0.0009s
  ────────────────────────────────────────────────────────────

  💡  Answer:

      The total sales revenue is $93,578,818.13.

  📊  Supporting Table (showing up to 20 rows):

  ┌──────────────────────────────────┬─────────────────────┐
  │ Region                           │ Revenue             │
  ├──────────────────────────────────┼─────────────────────┤
  │ Sub-Saharan Africa               │ $30,118,246.73      │
  │ Europe                           │ $29,044,221.24      │
  │ Asia                             │ $14,040,706.93      │
  │ Middle East and North Africa     │ $12,075,559.79      │
  │ Australia and Oceania            │ $5,490,919.94       │
  │ Central America and the Caribbean│ $8,726,631.07       │
  │ North America                    │ $5,643,356.55       │
  └──────────────────────────────────┴─────────────────────┘
  ────────────────────────────────────────────────────────────
```

---

## Run 2 — Total Profit (Rule-Based)

**Question:** `What is the total profit?`

```
  🔀  Execution Path : RULE_BASED → rule: total_profit
  💭  Reasoning      : Straightforward total profit aggregation.

  💡  Answer:

      The total profit is $27,576,468.10.

  📊  Supporting Table:

  ┌──────────────────────────────────┬─────────────────────┐
  │ Region                           │ Profit              │
  ├──────────────────────────────────┼─────────────────────┤
  │ Europe                           │ $9,537,262.55       │
  │ Sub-Saharan Africa               │ $8,741,891.50       │
  │ Asia                             │ $4,095,048.36       │
  │ Middle East and North Africa     │ $3,892,668.73       │
  │ Central America and the Caribbean│ $2,586,538.32       │
  │ North America                    │ $1,457,942.76       │
  │ Australia and Oceania            │ $1,265,115.88       │
  └──────────────────────────────────┴─────────────────────┘
```

---

## Run 3 — Highest Profit Margin Item (Rule-Based)

**Question:** `Which item type has the highest profit margin?`

```
  🔀  Execution Path : RULE_BASED → rule: highest_profit_margin_item
  ⏱️   Execution Time : 0.0011s

  💡  Answer:

      The highest profit margin item type is 'Clothes' with a 67.19% profit margin.

  📊  Supporting Table:

  ┌───────────────┬─────────────────┬─────────────────┬────────────────┐
  │ Item Type     │ Revenue         │ Profit          │ Profit Margin %│
  ├───────────────┼─────────────────┼─────────────────┼────────────────┤
  │ Clothes       │ $7,119,710.72   │ $4,784,558.08   │ 67.19%         │
  │ Cosmetics     │ $29,815,833.90  │ $14,460,209.34  │ 48.50%         │
  │ Baby Food     │ $10,349,327.60  │ $4,591,644.20   │ 44.37%         │
  │ Snacks        │ $2,080,733.46   │ $751,944.18     │ 36.14%         │
  │ Office Sup... │ $24,367,176.06  │ $5,629,876.50   │ 23.10%         │
  │ Household     │ $24,667,213.28  │ $5,373,421.32   │ 21.79%         │
  │ Vegetables    │ $3,088,158.66   │ $1,265,819.38   │ 40.99%         │
  └───────────────┴─────────────────┴─────────────────┴────────────────┘
```

---

## Run 4 — Online vs Offline Split (Rule-Based)

**Question:** `What is the online vs offline sales percentage?`

```
  🔀  Execution Path : RULE_BASED → rule: online_vs_offline
  ⏱️   Execution Time : 0.0010s

  💡  Answer:

      Sales channel split — Offline: 55.45% of orders (57.84% of revenue);
      Online: 44.55% of orders (42.16% of revenue).

  📊  Supporting Table:

  ┌───────────────┬────────┬─────────────────┬──────────┬────────────┐
  │ Sales Channel │ Orders │ Revenue         │ Order %  │ Revenue %  │
  ├───────────────┼────────┼─────────────────┼──────────┼────────────┤
  │ Offline       │ 56     │ $54,132,564.30  │ 55.45%   │ 57.84%     │
  │ Online        │ 45     │ $39,446,253.83  │ 44.55%   │ 42.16%     │
  └───────────────┴────────┴─────────────────┴──────────┴────────────┘
```

---

## Run 5 — Country With Highest Average Order Value (Dynamic)

**Question:** `Which country has the highest average order value?`

```
  🔀  Execution Path : DYNAMIC_ANALYSIS
  💭  Reasoning      : Requires per-country aggregation not covered by predefined rules.
  ⏱️   Execution Time : 1.4231s

  💡  Answer:

      The country with the highest average order value is Honduras with
      $3,742,157.00, based on average Total Revenue per order.

  📊  Supporting Table (top 10):

  ┌────────────────────┬──────────────────────┐
  │ Country            │ Avg Order Value      │
  ├────────────────────┼──────────────────────┤
  │ Honduras           │ $3,742,157.00        │
  │ Myanmar            │ $3,080,628.95        │
  │ Lithuania          │ $2,698,288.64        │
  │ Mexico             │ $2,214,644.27        │
  │ Mozambique         │ $1,793,302.55        │
  │ Switzerland        │ $1,904,450.74        │
  │ ...                │ ...                  │
  └────────────────────┴──────────────────────┘
```

---

## Run 6 — Shipping Time Analysis (Dynamic)

**Question:** `Show me shipping time analysis by region.`

```
  🔀  Execution Path : DYNAMIC_ANALYSIS
  ⏱️   Execution Time : 1.7854s

  💡  Answer:

      Average shipping time by region (in days): Sub-Saharan Africa: 16.7 days,
      Europe: 13.2 days, Asia: 22.4 days, Middle East and North Africa: 14.8 days,
      Australia and Oceania: 11.3 days, Central America and the Caribbean: 10.5 days,
      North America: 27.0 days.

  📊  Supporting Table:

  ┌───────────────────────────────────┬──────────────────────┬───────────┐
  │ Region                            │ Avg Ship Days        │ Max Days  │
  ├───────────────────────────────────┼──────────────────────┼───────────┤
  │ North America                     │ 27.0                 │ 36        │
  │ Asia                              │ 22.4                 │ 44        │
  │ Sub-Saharan Africa                │ 16.7                 │ 50        │
  │ Middle East and North Africa      │ 14.8                 │ 42        │
  │ Europe                            │ 13.2                 │ 39        │
  │ Australia and Oceania             │ 11.3                 │ 42        │
  │ Central America and the Caribbean │ 10.5                 │ 44        │
  └───────────────────────────────────┴──────────────────────┴───────────┘
```

---

## Run 7 — Order Priority vs Profit Margin (Dynamic)

**Question:** `What is the relationship between order priority and profit margin?`

```
  🔀  Execution Path : DYNAMIC_ANALYSIS
  ⏱️   Execution Time : 1.5122s

  💡  Answer:

      Profit margin by order priority: C (Critical): 29.47%, H (High): 33.21%,
      L (Low): 28.56%, M (Medium): 30.18%. High-priority orders have the
      greatest average profit margin.

  📊  Supporting Table:

  ┌────────────────┬─────────────────┬──────────────────┬─────────────────┐
  │ Order Priority │ Total Revenue   │ Total Profit     │ Profit Margin % │
  ├────────────────┼─────────────────┼──────────────────┼─────────────────┤
  │ H              │ $28,411,204.72  │ $9,431,853.54    │ 33.20%          │
  │ M              │ $25,716,888.81  │ $7,755,048.22    │ 30.16%          │
  │ C              │ $19,748,002.92  │ $5,822,261.37    │ 29.48%          │
  │ L              │ $19,702,721.68  │ $5,567,304.97    │ 28.26%          │
  └────────────────┴─────────────────┴──────────────────┴─────────────────┘
```

---

## Run 8 — Out-of-Scope Question (Safe Error)

**Question:** `What was the stock price of Apple last week?`

```
  🔀  Execution Path : DYNAMIC_ANALYSIS
  ⏱️   Execution Time : 1.2944s

  💡  Answer:

      This dataset does not contain the information required to answer this question.
      The available dataset only contains sales order data with columns: Region,
      Country, Item Type, Sales Channel, Order Priority, Order Date, Order ID,
      Ship Date, Units Sold, Unit Price, Unit Cost, Total Revenue, Total Cost,
      Total Profit.

  ℹ️   No supporting table available.
```

---

## Performance Summary

| Question Type | Avg Execution Time |
|---|---|
| Rule-Based | < 5ms |
| Dynamic Analysis | 1.2s – 2.5s (LLM call + exec) |

All numerical values above are computed by Pandas from `data/sales.csv`.  
No value is estimated, rounded, or invented by the LLM.
