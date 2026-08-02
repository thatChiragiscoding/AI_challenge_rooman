# HOW_IT_COMPUTES.md

## How the CSV Q&A Agent Computes Answers

This document explains, at the technical level, exactly how every answer in this agent is computed — and why no number is ever fabricated by the LLM.

---

## The Core Principle: Code ≠ Answer

The LLM in this system is used **twice**, but never to produce numbers.

| LLM Call | Input | Output |
|---|---|---|
| **Intent Router** | User question | A JSON label: `RULE_BASED` or `DYNAMIC_ANALYSIS` |
| **Code Generator** | Question + schema | A Python function: `def analyze(df): ...` |

The LLM never sees the data values. It only sees column names and types.  
Numbers are computed by **Python / Pandas** running against the real DataFrame.

---

## Component-by-Component Walkthrough

### 1 — Dataset Loader (`schema.py`)

```python
df, meta = load_dataset("data/sales.csv")
```

- Reads with `pd.read_csv()` or `pd.read_excel()`.
- Strips whitespace from all column names.
- Detects date columns by name heuristic (e.g., `Order Date`, `Ship Date`) and parses them with `pd.to_datetime()`.
- Infers column types: `numeric`, `datetime`, `categorical`, `boolean`.
- Builds a `DatasetMeta` dict including `schema_summary` — a one-line string like:

```
101 rows × 14 columns; numeric: [Order ID, Units Sold, Unit Price, ...]; dates: [Order Date, Ship Date]; all columns: [Region, Country, ...]
```

This schema summary is what the LLMs receive — **not the data values**.

---

### 2 — AI Intent Router (`router.py`)

```python
decision = router.route(question, meta)
```

**LLM Call #1** — classification only.

System prompt explicitly states:

> You must NEVER compute, estimate, or guess any numerical answer.  
> You must NEVER answer the question itself — only classify it.

The LLM returns JSON like:

```json
{
  "path": "RULE_BASED",
  "rule_key": "total_revenue",
  "reasoning": "The question asks for total sales revenue, which maps to the total_revenue rule."
}
```

or:

```json
{
  "path": "DYNAMIC_ANALYSIS",
  "rule_key": null,
  "reasoning": "This question requires custom aggregation not covered by predefined rules."
}
```

Temperature is set to `0.0` — the classification is deterministic given the same input.

---

### 3a — Rule Engine (`rule_engine.py`) — RULE_BASED path

Each rule is a standalone Python function. Example for `total_revenue`:

```python
def total_revenue(df: pd.DataFrame) -> RuleResult:
    total = df["Total Revenue"].sum()           # Pure Pandas — no LLM
    table = df.groupby("Region")["Total Revenue"].sum().reset_index()...
    return RuleResult(
        answer=f"The total sales revenue is ${total:,.2f}.",
        table=table,
    )
```

- **No LLM call** in this path.
- The function directly accesses `df` columns and runs `.sum()`, `.groupby()`, `.idxmax()`, etc.
- The `answer` string is formatted using f-strings with Python's `{value:,.2f}` format — the number in the string is the computed Pandas value.

**Registry lookup:**

```python
result = RULE_REGISTRY["total_revenue"](df)
```

---

### 3b — Dynamic Analysis Engine (`dynamic_engine.py`) — DYNAMIC_ANALYSIS path

**LLM Call #2** — code generation only.

System prompt instructs:

> You must NEVER invent, estimate, or hard-code any numerical values.  
> Every number in the answer MUST come from a Pandas computation on `df`.  
> The function signature must be exactly: `def analyze(df):`  
> Return: `{"answer": str, "table": pd.DataFrame | None}`

Example generated code for *"Which country has the highest average order value?"*:

```python
def analyze(df):
    avg_by_country = (
        df.groupby("Country")["Total Revenue"]
        .mean()
        .sort_values(ascending=False)
        .reset_index()
        .rename(columns={"Total Revenue": "Avg Order Value"})
    )
    top = avg_by_country.iloc[0]
    answer = (
        f"The country with the highest average order value is "
        f"{top['Country']} with ${top['Avg Order Value']:,.2f}."
    )
    avg_by_country["Avg Order Value"] = avg_by_country["Avg Order Value"].map("${:,.2f}".format)
    return {"answer": answer, "table": avg_by_country}
```

**Code execution:**

```python
exec_globals = {"pd": pd, "np": np, "__builtins__": __builtins__}
exec(compiled_code, exec_globals)
result = exec_globals["analyze"](df_copy)
```

- The generated code runs against a **copy** of `df`, so the original data is never mutated.
- Any exception during `exec()` produces a structured error — **never a fabricated answer**.
- The execution namespace only exposes `pd`, `np`, and builtins — no filesystem or network access.

---

### 4 — Execution Engine (`executor.py`)

```python
result = engine.execute(decision, question, df, meta)
```

Handles:
- Routing to the correct engine based on `decision["path"]`
- `time.perf_counter()` wall-clock timing
- Catching all exceptions — wrapping them as structured error results
- Passing results to `format_result()` for terminal rendering

**Output shape (always):**

```python
{
    "execution_path": "RULE_BASED" | "DYNAMIC_ANALYSIS" | "ERROR",
    "answer": "The total sales revenue is $93,578,818.13.",
    "table": pd.DataFrame(...),
    "execution_time": 0.0012,
    "error": None,
}
```

---

## Hallucination Prevention — The Contract

```
┌─────────────────────────────────────────────────────┐
│  What the LLM sees:  Column names + data types      │
│  What the LLM does:  Write code OR classify         │
│  What the LLM NEVER does: Compute, estimate, invent │
└─────────────────────────────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────────────┐
│  What Python sees:   Real DataFrame                 │
│  What Python does:   .sum() .mean() .groupby() etc. │
│  What Python returns: Verified numbers              │
└─────────────────────────────────────────────────────┘
```

If the data does not support the answer:
- Rule Engine: the Pandas result will be `NaN` or an empty DataFrame → handled explicitly.
- Dynamic Engine: the generated function returns `"This dataset does not contain..."` → shown verbatim.
- Code crash: the executor catches the exception and returns a safe error → **never invents data**.

---

## Temperature Settings

| LLM Usage | Temperature | Reason |
|---|---|---|
| Intent Router | `0.0` | Deterministic classification — same question always routes the same way |
| Code Generator | `0.0` | Deterministic code — reduces syntax variance and hallucination risk |

---

## Data Flow Diagram

```
User Question
     │
     ▼
[schema_summary string] ──→ Router LLM ──→ JSON { path, rule_key }
                                                      │
                                     ┌────────────────┴──────────────────┐
                                     │                                   │
                          path = RULE_BASED               path = DYNAMIC_ANALYSIS
                                     │                                   │
                          rule_engine.py                    [schema_summary] ──→ LLM
                         RULE_REGISTRY[key](df)              ← Python code string
                                     │                       exec(code, {pd, np})
                                     │                       analyze(df_copy)
                                     │                                   │
                                     └───────────────┬───────────────────┘
                                                     │
                                              ExecutionResult
                                       { answer, table, path, time }
                                                     │
                                              format_result()
                                                     │
                                            Terminal Output
```
