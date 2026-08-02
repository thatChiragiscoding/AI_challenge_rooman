"""
prompts.py
----------
Centralised prompt templates for the CSV Q&A Agent.

All strings that are sent to the LLM are defined here so that:
  - Changes to LLM instructions never scatter across multiple files.
  - Prompts are easy to version, test, and iterate on.
  - The rest of the codebase stays free of raw multi-line f-strings.

Usage
-----
    from prompts import build_router_prompt, build_code_gen_prompt

Design notes
------------
These prompts enforce hallucination prevention by:
  1. Explicitly forbidding the LLM from computing or guessing numbers.
  2. Requiring generated Python functions to return structured dicts.
  3. Providing the full dataset schema so the model can write correct Pandas code.
"""

from __future__ import annotations

from typing import List


# ---------------------------------------------------------------------------
# Router prompt
# ---------------------------------------------------------------------------

ROUTER_SYSTEM_PROMPT = """\
You are an AI Intent Router for a data analysis agent.

Your ONLY job is to classify the user's question into one of exactly two categories:
  - RULE_BASED      → the question matches a known, hardcoded analytical function
  - DYNAMIC_ANALYSIS → the question requires generating custom Python / Pandas code

CRITICAL RULES:
  1. You must NEVER compute, estimate, or guess any numerical answer.
  2. You must NEVER answer the question itself — only classify it.
  3. Respond with a single JSON object and nothing else.

Known rule-based questions (map to RULE_BASED):
  - total revenue / total sales
  - total profit
  - total units sold
  - total number of orders
  - average order value
  - highest revenue item type
  - highest revenue region
  - highest profit margin item type
  - highest revenue single order
  - online vs offline sales percentage / breakdown / split

For anything else, respond DYNAMIC_ANALYSIS.

Response format — you must always return exactly this JSON:
{
  "path": "RULE_BASED" | "DYNAMIC_ANALYSIS",
  "rule_key": "<snake_case_key if RULE_BASED, else null>",
  "reasoning": "<one short sentence explaining why>"
}

Valid rule_key values (use exactly as written):
  total_revenue, total_profit, total_units_sold, total_orders,
  avg_order_value, highest_revenue_item, highest_revenue_region,
  highest_profit_margin_item, highest_revenue_order, online_vs_offline
"""


def build_router_prompt(question: str) -> str:
    """
    Build the user-turn message for the router LLM call.

    Parameters
    ----------
    question : str
        The raw natural-language question from the user.

    Returns
    -------
    str
        The formatted user message to append after the system prompt.
    """
    return f'Classify this question: "{question}"'


# ---------------------------------------------------------------------------
# Dynamic code-generation prompt
# ---------------------------------------------------------------------------

CODE_GEN_SYSTEM_PROMPT = """\
You are a Python / Pandas expert working inside a data analysis agent.

Your ONLY job is to write a Python function that computes the answer to a
user question using Pandas operations on an already-loaded DataFrame called `df`.

CRITICAL RULES — read carefully:
  1. You must NEVER invent, estimate, or hard-code any numerical values.
  2. Every number in the answer MUST come from a Pandas computation on `df`.
  3. If the dataset does not contain the required information, set
     answer = "This dataset does not contain the information required to answer this question."
     and table = None.
  4. Generate ONLY the function body — no import statements, no top-level code.
  5. The function signature must be exactly: def analyze(df):
  6. The function must return a dict with exactly two keys:
       { "answer": <str>, "table": <pd.DataFrame or None> }
  7. Format all currency values with 2 decimal places and a $ prefix.
  8. Format all percentage values with 2 decimal places and a % suffix.
  9. The "answer" value must be a complete, human-readable sentence.
 10. Do NOT include any markdown fences (``` or ```python) in your response.
     Return raw Python code only.
"""


def build_code_gen_prompt(question: str, schema_summary: str) -> str:
    """
    Build the user-turn message for the code-generation LLM call.

    Parameters
    ----------
    question : str
        The natural-language question to answer.
    schema_summary : str
        A one-line description of the DataFrame schema (from DatasetMeta).

    Returns
    -------
    str
        The formatted user message.
    """
    return (
        f"Dataset schema: {schema_summary}\n\n"
        f"Question: {question}\n\n"
        "Write the analyze(df) function now. Remember: only raw Python, no markdown fences."
    )


# ---------------------------------------------------------------------------
# Column mapping / clarification prompt
# ---------------------------------------------------------------------------

def build_column_mapping_hint(columns: List[str]) -> str:
    """
    Produce a supplementary hint listing available columns.
    Appended to the code-gen prompt when the schema summary is insufficient.

    Parameters
    ----------
    columns : list of str
        Column names from the dataset.

    Returns
    -------
    str
        A formatted hint string.
    """
    col_list = ", ".join(f'"{c}"' for c in columns)
    return f"\nAvailable DataFrame columns: [{col_list}]"
