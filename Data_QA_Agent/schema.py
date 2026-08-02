"""
schema.py
---------
Component 1 — Dataset Loader & Schema Inference

Responsibilities:
  - Load CSV or Excel files into a Pandas DataFrame
  - Validate the dataset (non-empty, required structure)
  - Infer and annotate column data types
  - Parse date columns automatically
  - Build and return rich dataset metadata

Returns a DatasetMeta TypedDict describing the loaded dataset.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, TypedDict

import pandas as pd
import numpy as np


# ---------------------------------------------------------------------------
# Type definitions
# ---------------------------------------------------------------------------

class DatasetMeta(TypedDict):
    """Structured metadata for a loaded dataset."""
    file_path: str
    file_name: str
    row_count: int
    column_count: int
    columns: List[str]
    types: Dict[str, str]           # column name → human-readable type label
    date_columns: List[str]
    numeric_columns: List[str]
    categorical_columns: List[str]
    sample_values: Dict[str, List[Any]]
    missing_values: Dict[str, int]  # column name → count of nulls
    schema_summary: str             # one-line human-readable description


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def load_dataset(file_path: str) -> tuple[pd.DataFrame, DatasetMeta]:
    """
    Load a CSV or Excel file, infer schema, and return (df, metadata).

    Parameters
    ----------
    file_path : str
        Absolute or relative path to a .csv or .xlsx / .xls file.

    Returns
    -------
    df : pd.DataFrame
        The loaded and type-coerced DataFrame.
    meta : DatasetMeta
        Rich metadata describing the dataset.

    Raises
    ------
    FileNotFoundError
        If the file does not exist at the given path.
    ValueError
        If the file format is unsupported or the dataset is empty.
    """
    _validate_file_exists(file_path)

    ext = os.path.splitext(file_path)[1].lower()
    df = _read_file(file_path, ext)

    if df.empty:
        raise ValueError(f"Dataset at '{file_path}' is empty — nothing to analyse.")

    # Strip column name whitespace
    df.columns = [c.strip() for c in df.columns]

    # Attempt to parse date-like columns
    df, date_columns = _parse_dates(df)

    # Infer human-readable type labels
    types = _infer_types(df)

    numeric_columns = [c for c, t in types.items() if t == "numeric"]
    categorical_columns = [c for c, t in types.items() if t == "categorical"]

    sample_values = {
        col: df[col].dropna().head(5).tolist()
        for col in df.columns
    }

    missing_values = {
        col: int(df[col].isna().sum())
        for col in df.columns
    }

    meta: DatasetMeta = {
        "file_path": os.path.abspath(file_path),
        "file_name": os.path.basename(file_path),
        "row_count": len(df),
        "column_count": len(df.columns),
        "columns": list(df.columns),
        "types": types,
        "date_columns": date_columns,
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,
        "sample_values": sample_values,
        "missing_values": missing_values,
        "schema_summary": _build_schema_summary(df, date_columns, numeric_columns),
    }

    return df, meta


def format_metadata_display(meta: DatasetMeta) -> str:
    """
    Render dataset metadata as a pretty-printed string for CLI display.

    Parameters
    ----------
    meta : DatasetMeta
        The metadata dict returned by load_dataset().

    Returns
    -------
    str
        A formatted multi-line string suitable for terminal output.
    """
    lines: List[str] = []
    sep = "─" * 60

    lines.append(sep)
    lines.append(f"  📂  File       : {meta['file_name']}")
    lines.append(f"  📊  Rows       : {meta['row_count']:,}")
    lines.append(f"  📋  Columns    : {meta['column_count']}")
    lines.append(sep)

    lines.append("\n  Column Schema:")
    lines.append(f"  {'Column':<35} {'Type':<15} {'Nulls'}")
    lines.append(f"  {'─'*35} {'─'*15} {'─'*5}")

    for col in meta["columns"]:
        col_type = meta["types"].get(col, "unknown")
        nulls = meta["missing_values"].get(col, 0)
        null_str = f"{nulls}" if nulls > 0 else "–"
        lines.append(f"  {col:<35} {col_type:<15} {null_str}")

    lines.append("")
    lines.append(f"  Date columns     : {', '.join(meta['date_columns']) or 'None detected'}")
    lines.append(f"  Numeric columns  : {', '.join(meta['numeric_columns'])}")
    lines.append(sep)

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _validate_file_exists(file_path: str) -> None:
    """Raise FileNotFoundError if the path does not point to an existing file."""
    if not os.path.isfile(file_path):
        raise FileNotFoundError(
            f"Dataset file not found: '{file_path}'\n"
            "Please verify the path and try again."
        )


def _read_file(file_path: str, ext: str) -> pd.DataFrame:
    """
    Dispatch to the correct Pandas reader based on file extension.

    Supports: .csv, .xlsx, .xls
    """
    if ext == ".csv":
        return pd.read_csv(file_path, thousands=",", low_memory=False)
    elif ext in (".xlsx", ".xls"):
        return pd.read_excel(file_path)
    else:
        raise ValueError(
            f"Unsupported file format '{ext}'. "
            "Only CSV (.csv) and Excel (.xlsx / .xls) files are supported."
        )


def _parse_dates(df: pd.DataFrame) -> tuple[pd.DataFrame, List[str]]:
    """
    Attempt to coerce any column whose name contains date-like keywords
    (or whose values look like dates) into datetime dtype.

    Returns the mutated DataFrame and a list of successfully parsed date columns.
    """
    DATE_KEYWORDS = {"date", "time", "timestamp", "created", "updated", "shipped", "order"}
    date_columns: List[str] = []

    for col in df.columns:
        col_lower = col.lower()
        is_date_name = any(kw in col_lower for kw in DATE_KEYWORDS)
        is_object = df[col].dtype == object

        if is_date_name and is_object:
            try:
                parsed = pd.to_datetime(df[col], infer_datetime_format=True, errors="coerce")
                # Only accept the parse if at least 80% of values converted successfully
                success_rate = parsed.notna().sum() / max(len(df), 1)
                if success_rate >= 0.8:
                    df[col] = parsed
                    date_columns.append(col)
            except Exception:
                pass  # Leave column as-is if parsing fails

    return df, date_columns


def _infer_types(df: pd.DataFrame) -> Dict[str, str]:
    """
    Map each DataFrame column to a human-readable type label:
      - "numeric"     → int64, float64, etc.
      - "datetime"    → datetime64
      - "boolean"     → bool
      - "categorical" → object / string columns
    """
    type_map: Dict[str, str] = {}
    for col in df.columns:
        dtype = df[col].dtype
        if pd.api.types.is_bool_dtype(dtype):
            type_map[col] = "boolean"
        elif pd.api.types.is_numeric_dtype(dtype):
            type_map[col] = "numeric"
        elif pd.api.types.is_datetime64_any_dtype(dtype):
            type_map[col] = "datetime"
        else:
            type_map[col] = "categorical"
    return type_map


def _build_schema_summary(
    df: pd.DataFrame,
    date_columns: List[str],
    numeric_columns: List[str],
) -> str:
    """Produce a one-line human-readable schema summary for LLM context."""
    return (
        f"{len(df)} rows × {len(df.columns)} columns; "
        f"numeric: [{', '.join(numeric_columns)}]; "
        f"dates: [{', '.join(date_columns) or 'none'}]; "
        f"all columns: [{', '.join(df.columns.tolist())}]"
    )
