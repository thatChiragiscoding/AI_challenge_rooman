# CSV / Data Q&A Agent

A production-quality, modular Python agent that answers natural-language analytical questions about CSV datasets using **real Pandas computation** — never hallucinated numbers.

Built with [Groq](https://console.groq.com) + `llama-3.3-70b-versatile`. No LangChain, no heavy frameworks.

---

## Features

| Feature | Detail |
|---|---|
| **Zero hallucination** | Every number comes from Pandas computation on the actual data |
| **AI Intent Router** | LLM classifies questions only — never computes answers |
| **Rule Engine** | 10 deterministic, fully-tested Pandas functions for common queries |
| **Dynamic Analysis** | LLM-generated `analyze(df)` code for arbitrary questions |
| **Auto schema detection** | Column types, date parsing, null counts inferred automatically |
| **Rich CLI output** | ASCII tables, timing, execution path shown for every answer |
| **CSV & Excel** | Supports `.csv`, `.xlsx`, `.xls` files |

---

## Repository Structure

```
Data_QA_Agent/
│
├── agent.py            ← Entry point — interactive CLI loop
├── router.py           ← Component 2: AI Intent Router (LLM classification)
├── rule_engine.py      ← Component 3: 10 deterministic Pandas rules
├── dynamic_engine.py   ← Component 4: LLM code generation + execution
├── executor.py         ← Component 5: Orchestration, timing, formatting
├── schema.py           ← Component 1: Dataset loader + metadata inference
├── prompts.py          ← All LLM prompt templates (centralised)
│
├── data/
│   └── sales.csv       ← Sample dataset (100 rows, 14 columns)
│
├── outputs/            ← Session artefacts directory
│
├── README.md
├── HOW_IT_COMPUTES.md
├── sample_runs.md
├── requirements.txt
└── .env.example
```

---

## Quick Start

### 1 — Clone the repository

```bash
git clone <repo-url>
cd Data_QA_Agent
```

### 2 — Create and activate a virtual environment

**Windows (PowerShell)**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
python -m venv venv
source venv/bin/activate
```

### 3 — Install dependencies

```bash
pip install -r requirements.txt
```

### 4 — Configure your Groq API key

```bash
cp .env.example .env
```

Open `.env` and replace `your_groq_api_key_here` with your real key from [console.groq.com/keys](https://console.groq.com/keys).

```
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### 5 — Run the agent

```bash
python agent.py
```

To use a different dataset:

```bash
python agent.py --data path/to/your/file.csv
python agent.py --data path/to/your/file.xlsx
```

To enable debug logging:

```bash
python agent.py --log-level DEBUG
```

---

## Sample Interaction

```
╔══════════════════════════════════════════════════════╗
║        CSV / Data Q&A Agent   v1.0                  ║
║        Powered by Groq  •  llama-3.3-70b            ║
║        Zero Hallucination • Real Pandas Computation  ║
╚══════════════════════════════════════════════════════╝

  ✅  Dataset loaded successfully.

  📂  File       : sales.csv
  📊  Rows       : 101
  📋  Columns    : 14

  ❓  Your question: What is the total revenue?

  🔀  Execution Path : RULE_BASED
  ⏱️   Execution Time : 0.0012s

  💡  Answer:
      The total sales revenue is $93,578,818.13.

  📊  Supporting Table:
  ┌──────────────────────────────────┬─────────────────────┐
  │ Region                           │ Revenue             │
  ├──────────────────────────────────┼─────────────────────┤
  │ Sub-Saharan Africa               │ $30,118,246.73      │
  │ Europe                           │ $29,044,221.24      │
  │ ...                              │ ...                 │
  └──────────────────────────────────┴─────────────────────┘
```

---

## Supported Questions

### Rule-Based (deterministic, instant)

| Question | Rule Key |
|---|---|
| What is the total revenue? | `total_revenue` |
| What is the total profit? | `total_profit` |
| How many units were sold? | `total_units_sold` |
| How many orders are there? | `total_orders` |
| What is the average order value? | `avg_order_value` |
| Which item type has the highest revenue? | `highest_revenue_item` |
| Which region has the highest revenue? | `highest_revenue_region` |
| Which item has the highest profit margin? | `highest_profit_margin_item` |
| Which single order has the highest revenue? | `highest_revenue_order` |
| What is the online vs offline split? | `online_vs_offline` |

### Dynamic (LLM-generated code, executed in real-time)

- Revenue growth by region
- Country with highest average order value
- Shipping time analysis
- Relationship between order priority and profit margin
- Item types sold through only one channel
- Profit margin variance by category
- Region ranking by total profit
- ... and any other analytical question about the dataset

---

## Architecture

```
User Question
      │
      ▼
AI Intent Router (LLM — classification only)
      │
 ┌────┴──────────────────┐
 │                       │
 ▼                       ▼
Rule Engine         Dynamic Analysis Engine
(Pandas functions)  (LLM writes code → executed by Python)
 │                       │
 └──────────┬────────────┘
            │
            ▼
      Execution Engine
   (orchestrate, time, format)
            │
            ▼
   Answer + Table + Metadata
```

See [HOW_IT_COMPUTES.md](HOW_IT_COMPUTES.md) for an in-depth technical explanation.

---

## Hallucination Prevention

This agent enforces a strict two-layer guarantee:

1. **The Router LLM** is only allowed to output a JSON classification label. It cannot compute any numbers.
2. **The Code-Gen LLM** writes a Python function. It does not return an answer — it returns code that Python executes against the DataFrame.

Every number the user sees comes from `pandas` computation on the real uploaded data.

If the data does not support an answer, the agent returns:

> This dataset does not contain the information required to answer this question.

---

## Requirements

| Package | Version |
|---|---|
| `groq` | ≥ 0.9.0 |
| `pandas` | ≥ 2.0.0 |
| `numpy` | ≥ 1.24.0 |
| `python-dotenv` | ≥ 1.0.0 |
| `openpyxl` | ≥ 3.1.0 |

Python ≥ 3.9 required.

---

## License

MIT
