"""
agent.py
--------
Entry point — CSV / Data Q&A Agent

Workflow:
  1. Load the dataset from data/sales.csv (or a CLI-supplied path).
  2. Display dataset summary.
  3. Enter an interactive question loop.
  4. For each question:
       a. Route via IntentRouter (LLM classification only)
       b. Execute via ExecutionEngine (real Pandas computation)
       c. Print the answer, supporting table, path, and execution time.
  5. Exit cleanly on 'quit', 'exit', or Ctrl-C.

Usage:
  python agent.py
  python agent.py --data path/to/your/file.csv
  python agent.py --data path/to/your/file.xlsx
  python agent.py --log-level DEBUG
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Load .env before any module imports that depend on env vars
load_dotenv()

from dynamic_engine import DynamicAnalysisEngine
from executor import ExecutionEngine, format_result
from router import IntentRouter
from schema import DatasetMeta, format_metadata_display, load_dataset

# ---------------------------------------------------------------------------
# Logging configuration
# ---------------------------------------------------------------------------

def _configure_logging(level: str) -> None:
    """Configure root logger to the requested level with a clean format."""
    numeric_level = getattr(logging, level.upper(), logging.WARNING)
    logging.basicConfig(
        level=numeric_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


# ---------------------------------------------------------------------------
# Banner / UI helpers
# ---------------------------------------------------------------------------

BANNER = r"""
╔══════════════════════════════════════════════════════╗
║        CSV / Data Q&A Agent   v1.0                  ║
║        Powered by Groq  •  llama-3.3-70b            ║
║        Zero Hallucination • Real Pandas Computation  ║
╚══════════════════════════════════════════════════════╝
"""

HELP_TEXT = """
  Type any analytical question about the dataset.
  Examples:
    • What is the total revenue?
    • Which item type has the highest profit margin?
    • What is the online vs offline sales split?
    • Which country has the highest average order value?
    • Show me shipping time analysis by region.

  Commands:
    help   → show this help text
    quit   → exit the agent
    exit   → exit the agent
"""

SAMPLE_QUESTIONS = [
    "What is the total revenue?",
    "What is the total profit?",
    "Which item type generated the highest revenue?",
    "What is the online vs offline percentage split?",
    "Which region has the highest revenue?",
]


def _print_banner() -> None:
    print(BANNER)


def _print_help() -> None:
    print(HELP_TEXT)


def _print_sample_questions() -> None:
    print("\n  💬  Try one of these sample questions to get started:\n")
    for i, q in enumerate(SAMPLE_QUESTIONS, 1):
        print(f"     {i}. {q}")
    print()


# ---------------------------------------------------------------------------
# Main agent loop
# ---------------------------------------------------------------------------

def run_agent(data_path: str) -> None:
    """
    Initialise all components and run the interactive question loop.

    Parameters
    ----------
    data_path : str
        Path to the CSV or Excel file to analyse.
    """
    _print_banner()
    print("  🚀  Initialising agent components...")

    # ── 1. Load dataset ────────────────────────────────────────────────────
    try:
        df, meta = load_dataset(data_path)
    except (FileNotFoundError, ValueError) as exc:
        print(f"\n  ❌  Failed to load dataset: {exc}\n")
        sys.exit(1)

    print("\n  ✅  Dataset loaded successfully.\n")
    print(format_metadata_display(meta))

    # ── 2. Initialise components ───────────────────────────────────────────
    try:
        router = IntentRouter()
        dynamic_engine = DynamicAnalysisEngine()
        engine = ExecutionEngine(dynamic_engine)
    except EnvironmentError as exc:
        print(f"\n  ❌  Configuration error: {exc}\n")
        sys.exit(1)

    print("\n  ✅  Agent ready. Ask any question about the dataset.\n")
    _print_sample_questions()

    # ── 3. Interactive loop ────────────────────────────────────────────────
    while True:
        try:
            question = input("  ❓  Your question: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n  👋  Goodbye!\n")
            break

        if not question:
            continue

        if question.lower() in ("quit", "exit", "q"):
            print("\n  👋  Goodbye!\n")
            break

        if question.lower() == "help":
            _print_help()
            continue

        print(f"\n  🔍  Routing question: \"{question}\"\n")

        # ── 3a. Route ──────────────────────────────────────────────────────
        try:
            decision = router.route(question, meta)
            print(
                f"  🗺️   Router decision : {decision['path']}"
                + (f" → rule: {decision['rule_key']}" if decision["rule_key"] else "")
            )
            print(f"  💭  Reasoning        : {decision['reasoning']}\n")
        except Exception as exc:
            print(f"\n  ❌  Routing failed: {exc}\n")
            continue

        # ── 3b. Execute ────────────────────────────────────────────────────
        try:
            result = engine.execute(decision, question, df, meta)
        except Exception as exc:
            print(f"\n  ❌  Execution failed: {exc}\n")
            continue

        # ── 3c. Print result ───────────────────────────────────────────────
        print(format_result(result))
        print()

    # Persist a session log to outputs/ if it exists
    _save_session_marker()


def _save_session_marker() -> None:
    """Create the outputs/ directory if it doesn't exist (used for logs)."""
    outputs_dir = Path(__file__).parent / "outputs"
    outputs_dir.mkdir(exist_ok=True)


# ---------------------------------------------------------------------------
# CLI argument parsing
# ---------------------------------------------------------------------------

def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="CSV / Data Q&A Agent — answer natural-language questions using Pandas.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python agent.py
  python agent.py --data data/sales.csv
  python agent.py --data my_data.xlsx
  python agent.py --log-level DEBUG
        """,
    )
    parser.add_argument(
        "--data",
        default=str(Path(__file__).parent / "data" / "sales.csv"),
        help="Path to the CSV or Excel dataset file. (default: data/sales.csv)",
    )
    parser.add_argument(
        "--log-level",
        default="WARNING",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging verbosity level. (default: WARNING)",
    )
    return parser.parse_args()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    args = _parse_args()
    _configure_logging(args.log_level)
    run_agent(args.data)
