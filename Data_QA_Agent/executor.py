"""
executor.py
-----------
Component 5 — Execution Engine

Responsibilities:
  - Orchestrate calls to the Rule Engine or Dynamic Analysis Engine.
  - Format results uniformly.
  - Measure wall-clock execution time.
  - Handle and contain all exceptions so the top-level agent never crashes.
  - Return a standardised ExecutionResult to the agent.

This module is the single point of truth for what reaches the CLI output.
"""

from __future__ import annotations

import logging
import time
from typing import Any, Dict, Optional

import pandas as pd

from dynamic_engine import DynamicAnalysisEngine
from rule_engine import run_rule, RuleResult
from router import RouteDecision
from schema import DatasetMeta

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Return type
# ---------------------------------------------------------------------------

ExecutionResult = Dict[str, Any]
"""
Shape:
    {
        "execution_path": str,        # "RULE_BASED" | "DYNAMIC_ANALYSIS" | "ERROR"
        "answer": str,                # Human-readable answer sentence
        "table": pd.DataFrame | None, # Supporting breakdown table
        "execution_time": float,      # Seconds taken to compute the answer
        "error": str | None,          # Set only on failure
    }
"""


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

class ExecutionEngine:
    """
    Executes analytical computations for the Q&A agent.

    Routing decisions from the IntentRouter determine which engine is called.
    All output passes through this class before being rendered to the user.
    """

    def __init__(self, dynamic_engine: DynamicAnalysisEngine) -> None:
        """
        Parameters
        ----------
        dynamic_engine : DynamicAnalysisEngine
            A pre-initialised DynamicAnalysisEngine instance.
        """
        self._dynamic = dynamic_engine

    def execute(
        self,
        decision: RouteDecision,
        question: str,
        df: pd.DataFrame,
        meta: DatasetMeta,
    ) -> ExecutionResult:
        """
        Execute the correct analysis engine based on the router decision.

        Parameters
        ----------
        decision : RouteDecision
            Output from IntentRouter.route().
        question : str
            Original user question (needed for dynamic analysis).
        df : pd.DataFrame
            The loaded dataset.
        meta : DatasetMeta
            Dataset metadata.

        Returns
        -------
        ExecutionResult
            A dict containing the answer, table, path, timing, and error info.
        """
        start = time.perf_counter()

        try:
            if decision["path"] == "RULE_BASED":
                result = self._run_rule(decision["rule_key"], df)
            else:
                result = self._run_dynamic(question, df, meta)
        except Exception as exc:
            elapsed = time.perf_counter() - start
            logger.exception("ExecutionEngine.execute() failed: %s", exc)
            return _error_result(
                path=decision["path"],
                message=f"An unexpected error occurred during execution: {exc}",
                elapsed=elapsed,
            )

        elapsed = time.perf_counter() - start

        return {
            "execution_path": decision["path"],
            "answer": result["answer"],
            "table": result.get("table"),
            "execution_time": round(elapsed, 4),
            "error": None,
        }

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _run_rule(rule_key: Optional[str], df: pd.DataFrame) -> Dict[str, Any]:
        """
        Delegate to the deterministic Rule Engine.

        Parameters
        ----------
        rule_key : str | None
            The key identifying which rule to run.
        df : pd.DataFrame
            The dataset.

        Returns
        -------
        dict with "answer" and "table".
        """
        if not rule_key:
            return {
                "answer": "Router indicated RULE_BASED but provided no rule_key.",
                "table": None,
            }
        result: RuleResult = run_rule(rule_key, df)
        return dict(result)

    def _run_dynamic(
        self,
        question: str,
        df: pd.DataFrame,
        meta: DatasetMeta,
    ) -> Dict[str, Any]:
        """Delegate to the Dynamic Analysis Engine."""
        return self._dynamic.analyze(question, df, meta)


# ---------------------------------------------------------------------------
# Formatting helper (used by agent.py for CLI rendering)
# ---------------------------------------------------------------------------

def format_result(result: ExecutionResult, max_rows: int = 20) -> str:
    """
    Render an ExecutionResult as a pretty-printed CLI string.

    Parameters
    ----------
    result : ExecutionResult
        The dict returned by ExecutionEngine.execute().
    max_rows : int
        Maximum number of table rows to display.

    Returns
    -------
    str
        A formatted multi-line string ready for print().
    """
    sep = "─" * 60
    lines = [sep]

    # Execution metadata header
    path_label = result["execution_path"]
    time_label = f"{result['execution_time']:.4f}s"
    lines.append(f"  🔀  Execution Path : {path_label}")
    lines.append(f"  ⏱️   Execution Time : {time_label}")
    lines.append(sep)

    # Error case
    if result.get("error"):
        lines.append(f"\n  ❌  Error: {result['error']}\n")
        lines.append(sep)
        return "\n".join(lines)

    # Answer
    lines.append(f"\n  💡  Answer:\n")
    for line in result["answer"].splitlines():
        lines.append(f"      {line}")
    lines.append("")

    # Supporting table
    table: Optional[pd.DataFrame] = result.get("table")
    if table is not None and not table.empty:
        lines.append(f"  📊  Supporting Table (showing up to {max_rows} rows):\n")
        display = table.head(max_rows)
        # Render as aligned text table
        lines.append(_render_table(display))
        lines.append("")
    else:
        lines.append("  ℹ️   No supporting table available.")
        lines.append("")

    lines.append(sep)
    return "\n".join(lines)


def _render_table(df: pd.DataFrame) -> str:
    """
    Render a DataFrame as a neatly padded ASCII table.

    Uses column max-width alignment for readability in any terminal.
    """
    # Convert all values to strings
    str_df = df.astype(str)
    headers = list(str_df.columns)

    # Compute column widths
    col_widths = {
        col: max(len(col), str_df[col].str.len().max())
        for col in headers
    }

    def pad(val: str, width: int) -> str:
        return val.ljust(width)

    # Header row
    header_row = "  │ " + " │ ".join(pad(h, col_widths[h]) for h in headers) + " │"
    sep_row = "  ├─" + "─┼─".join("─" * col_widths[h] for h in headers) + "─┤"
    top_row = "  ┌─" + "─┬─".join("─" * col_widths[h] for h in headers) + "─┐"
    bot_row = "  └─" + "─┴─".join("─" * col_widths[h] for h in headers) + "─┘"

    lines = [top_row, header_row, sep_row]
    for _, row in str_df.iterrows():
        data_row = "  │ " + " │ ".join(pad(str(row[h]), col_widths[h]) for h in headers) + " │"
        lines.append(data_row)
    lines.append(bot_row)

    return "\n".join(lines)


def _error_result(path: str, message: str, elapsed: float) -> ExecutionResult:
    """Build a structured error ExecutionResult."""
    return {
        "execution_path": "ERROR",
        "answer": message,
        "table": None,
        "execution_time": round(elapsed, 4),
        "error": message,
    }
