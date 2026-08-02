"""
rule_engine.py
--------------
Component 3 — Deterministic Rule Engine

Responsibilities:
  - Expose one function per known analytical question.
  - All computations are pure Pandas — zero LLM involvement.
  - Every function returns a standardised RuleResult dict.

Adding a new rule:
  1. Implement a function matching the signature: def fn(df: pd.DataFrame) -> RuleResult
  2. Register it in the RULE_REGISTRY at the bottom of this file.

Design:
  Each rule function is intentionally small and testable in isolation.
  The registry maps rule_key strings (used by the router) to callables.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, Optional, TypedDict

import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# Return type shared by all rule functions
# ---------------------------------------------------------------------------

class RuleResult(TypedDict):
    """Standardised output from every rule function."""
    answer: str             # Human-readable answer sentence
    table: Optional[pd.DataFrame]   # Supporting breakdown table (may be None)


# ---------------------------------------------------------------------------
# Helper: safe column accessor
# ---------------------------------------------------------------------------

def _require_columns(df: pd.DataFrame, *cols: str) -> None:
    """Raise KeyError if any of the requested columns are missing."""
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise KeyError(
            f"Column(s) not found in dataset: {missing}. "
            f"Available columns: {list(df.columns)}"
        )


# ---------------------------------------------------------------------------
# Rule 1 — Total Sales Revenue
# ---------------------------------------------------------------------------

def total_revenue(df: pd.DataFrame) -> RuleResult:
    """
    Compute total revenue by summing the 'Total Revenue' column.

    Returns a summary table broken down by Region.
    """
    _require_columns(df, "Total Revenue", "Region")

    total = df["Total Revenue"].sum()

    table = (
        df.groupby("Region")["Total Revenue"]
        .sum()
        .reset_index()
        .rename(columns={"Total Revenue": "Revenue"})
        .sort_values("Revenue", ascending=False)
        .assign(Revenue=lambda x: x["Revenue"].map("${:,.2f}".format))
    )

    return RuleResult(
        answer=f"The total sales revenue is ${total:,.2f}.",
        table=table,
    )


# ---------------------------------------------------------------------------
# Rule 2 — Total Profit
# ---------------------------------------------------------------------------

def total_profit(df: pd.DataFrame) -> RuleResult:
    """
    Compute total profit by summing the 'Total Profit' column.

    Returns a summary table broken down by Region.
    """
    _require_columns(df, "Total Profit", "Region")

    total = df["Total Profit"].sum()

    table = (
        df.groupby("Region")["Total Profit"]
        .sum()
        .reset_index()
        .rename(columns={"Total Profit": "Profit"})
        .sort_values("Profit", ascending=False)
        .assign(Profit=lambda x: x["Profit"].map("${:,.2f}".format))
    )

    return RuleResult(
        answer=f"The total profit is ${total:,.2f}.",
        table=table,
    )


# ---------------------------------------------------------------------------
# Rule 3 — Total Units Sold
# ---------------------------------------------------------------------------

def total_units_sold(df: pd.DataFrame) -> RuleResult:
    """
    Compute total units sold by summing the 'Units Sold' column.

    Returns a breakdown by Item Type.
    """
    _require_columns(df, "Units Sold", "Item Type")

    total = int(df["Units Sold"].sum())

    table = (
        df.groupby("Item Type")["Units Sold"]
        .sum()
        .reset_index()
        .sort_values("Units Sold", ascending=False)
        .assign(**{"Units Sold": lambda x: x["Units Sold"].map("{:,}".format)})
    )

    return RuleResult(
        answer=f"The total number of units sold is {total:,}.",
        table=table,
    )


# ---------------------------------------------------------------------------
# Rule 4 — Total Number of Orders
# ---------------------------------------------------------------------------

def total_orders(df: pd.DataFrame) -> RuleResult:
    """
    Count total distinct orders using 'Order ID'.

    Returns a breakdown of orders per Region.
    """
    _require_columns(df, "Order ID", "Region")

    total = df["Order ID"].nunique()

    table = (
        df.groupby("Region")["Order ID"]
        .nunique()
        .reset_index()
        .rename(columns={"Order ID": "Orders"})
        .sort_values("Orders", ascending=False)
    )

    return RuleResult(
        answer=f"The dataset contains {total:,} unique orders.",
        table=table,
    )


# ---------------------------------------------------------------------------
# Rule 5 — Average Order Value
# ---------------------------------------------------------------------------

def avg_order_value(df: pd.DataFrame) -> RuleResult:
    """
    Compute average revenue per order (Total Revenue / number of unique orders).

    Returns a breakdown of average order value per Region.
    """
    _require_columns(df, "Total Revenue", "Region", "Order ID")

    avg = df["Total Revenue"].sum() / df["Order ID"].nunique()

    table = (
        df.groupby("Region")
        .agg(
            Orders=("Order ID", "nunique"),
            Revenue=("Total Revenue", "sum"),
        )
        .reset_index()
        .assign(**{"Avg Order Value": lambda x: x["Revenue"] / x["Orders"]})
        .sort_values("Avg Order Value", ascending=False)
        [["Region", "Orders", "Revenue", "Avg Order Value"]]
        .assign(
            Revenue=lambda x: x["Revenue"].map("${:,.2f}".format),
            **{"Avg Order Value": lambda x: x["Avg Order Value"].map("${:,.2f}".format)},
        )
    )

    return RuleResult(
        answer=f"The average order value across all orders is ${avg:,.2f}.",
        table=table,
    )


# ---------------------------------------------------------------------------
# Rule 6 — Highest Revenue Item Type
# ---------------------------------------------------------------------------

def highest_revenue_item(df: pd.DataFrame) -> RuleResult:
    """
    Identify the Item Type that generated the most total revenue.

    Returns a full ranked breakdown of all item types by revenue.
    """
    _require_columns(df, "Total Revenue", "Item Type")

    by_item = (
        df.groupby("Item Type")["Total Revenue"]
        .sum()
        .sort_values(ascending=False)
    )
    top_item = by_item.index[0]
    top_revenue = by_item.iloc[0]

    table = (
        by_item.reset_index()
        .rename(columns={"Total Revenue": "Revenue"})
        .assign(Revenue=lambda x: x["Revenue"].map("${:,.2f}".format))
    )

    return RuleResult(
        answer=f"The highest revenue item type is '{top_item}' with ${top_revenue:,.2f} in total revenue.",
        table=table,
    )


# ---------------------------------------------------------------------------
# Rule 7 — Highest Revenue Region
# ---------------------------------------------------------------------------

def highest_revenue_region(df: pd.DataFrame) -> RuleResult:
    """
    Identify the Region that generated the most total revenue.

    Returns a full ranked breakdown of all regions by revenue.
    """
    _require_columns(df, "Total Revenue", "Region")

    by_region = (
        df.groupby("Region")["Total Revenue"]
        .sum()
        .sort_values(ascending=False)
    )
    top_region = by_region.index[0]
    top_revenue = by_region.iloc[0]

    table = (
        by_region.reset_index()
        .rename(columns={"Total Revenue": "Revenue"})
        .assign(Revenue=lambda x: x["Revenue"].map("${:,.2f}".format))
    )

    return RuleResult(
        answer=f"The highest revenue region is '{top_region}' with ${top_revenue:,.2f} in total revenue.",
        table=table,
    )


# ---------------------------------------------------------------------------
# Rule 8 — Highest Profit Margin Item Type
# ---------------------------------------------------------------------------

def highest_profit_margin_item(df: pd.DataFrame) -> RuleResult:
    """
    Identify the Item Type with the highest average profit margin.

    Profit margin = (Total Profit / Total Revenue) × 100

    Returns a ranked breakdown of profit margins by item type.
    """
    _require_columns(df, "Total Profit", "Total Revenue", "Item Type")

    by_item = (
        df.groupby("Item Type")
        .agg(
            Revenue=("Total Revenue", "sum"),
            Profit=("Total Profit", "sum"),
        )
        .assign(**{"Profit Margin %": lambda x: (x["Profit"] / x["Revenue"] * 100).round(2)})
        .sort_values("Profit Margin %", ascending=False)
    )

    top_item = by_item.index[0]
    top_margin = by_item["Profit Margin %"].iloc[0]

    table = (
        by_item.reset_index()
        [["Item Type", "Revenue", "Profit", "Profit Margin %"]]
        .assign(
            Revenue=lambda x: x["Revenue"].map("${:,.2f}".format),
            Profit=lambda x: x["Profit"].map("${:,.2f}".format),
            **{"Profit Margin %": lambda x: x["Profit Margin %"].map("{:.2f}%".format)},
        )
    )

    return RuleResult(
        answer=f"The highest profit margin item type is '{top_item}' with a {top_margin:.2f}% profit margin.",
        table=table,
    )


# ---------------------------------------------------------------------------
# Rule 9 — Highest Revenue Single Order
# ---------------------------------------------------------------------------

def highest_revenue_order(df: pd.DataFrame) -> RuleResult:
    """
    Identify the single order (by Order ID) with the highest Total Revenue.

    Returns the full row for that order.
    """
    _require_columns(df, "Total Revenue", "Order ID")

    idx = df["Total Revenue"].idxmax()
    top_row = df.loc[idx]
    order_id = int(top_row["Order ID"])
    revenue = top_row["Total Revenue"]

    table = df.loc[[idx]].copy()
    # Format monetary columns
    for col in ["Unit Price", "Unit Cost", "Total Revenue", "Total Cost", "Total Profit"]:
        if col in table.columns:
            table[col] = table[col].map("${:,.2f}".format)

    return RuleResult(
        answer=f"The highest revenue order is Order ID {order_id} with ${revenue:,.2f} in total revenue.",
        table=table,
    )


# ---------------------------------------------------------------------------
# Rule 10 — Online vs Offline Percentage
# ---------------------------------------------------------------------------

def online_vs_offline(df: pd.DataFrame) -> RuleResult:
    """
    Compute the revenue and order share of Online vs Offline sales channels.

    Returns a breakdown table showing order count, revenue, and percentages.
    """
    _require_columns(df, "Sales Channel", "Total Revenue", "Order ID")

    agg = (
        df.groupby("Sales Channel")
        .agg(
            Orders=("Order ID", "count"),
            Revenue=("Total Revenue", "sum"),
        )
        .reset_index()
    )

    total_orders = agg["Orders"].sum()
    total_revenue = agg["Revenue"].sum()

    agg["Order %"] = (agg["Orders"] / total_orders * 100).round(2)
    agg["Revenue %"] = (agg["Revenue"] / total_revenue * 100).round(2)

    # Build human-readable answer
    parts = []
    for _, row in agg.iterrows():
        parts.append(
            f"{row['Sales Channel']}: {row['Order %']:.2f}% of orders "
            f"({row['Revenue %']:.2f}% of revenue)"
        )
    answer_str = "Sales channel split — " + "; ".join(parts) + "."

    # Format table for display
    display_table = agg.copy()
    display_table["Revenue"] = display_table["Revenue"].map("${:,.2f}".format)
    display_table["Order %"] = display_table["Order %"].map("{:.2f}%".format)
    display_table["Revenue %"] = display_table["Revenue %"].map("{:.2f}%".format)

    return RuleResult(
        answer=answer_str,
        table=display_table,
    )


# ---------------------------------------------------------------------------
# Rule Registry
# ---------------------------------------------------------------------------

# Maps the rule_key strings used by the router to deterministic callables.
RULE_REGISTRY: Dict[str, Callable[[pd.DataFrame], RuleResult]] = {
    "total_revenue":             total_revenue,
    "total_profit":              total_profit,
    "total_units_sold":          total_units_sold,
    "total_orders":              total_orders,
    "avg_order_value":           avg_order_value,
    "highest_revenue_item":      highest_revenue_item,
    "highest_revenue_region":    highest_revenue_region,
    "highest_profit_margin_item": highest_profit_margin_item,
    "highest_revenue_order":     highest_revenue_order,
    "online_vs_offline":         online_vs_offline,
}


def run_rule(rule_key: str, df: pd.DataFrame) -> RuleResult:
    """
    Execute a deterministic rule function by its registry key.

    Parameters
    ----------
    rule_key : str
        One of the keys defined in RULE_REGISTRY.
    df : pd.DataFrame
        The loaded dataset DataFrame.

    Returns
    -------
    RuleResult
        The answer string and supporting table.

    Raises
    ------
    KeyError
        If rule_key is not found in RULE_REGISTRY.
    """
    if rule_key not in RULE_REGISTRY:
        raise KeyError(
            f"Unknown rule key: '{rule_key}'. "
            f"Valid keys: {sorted(RULE_REGISTRY.keys())}"
        )
    return RULE_REGISTRY[rule_key](df)
