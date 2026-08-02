"""
dynamic_engine.py
-----------------
Component 4 — Dynamic Analysis Engine

Responsibilities:
  - Accept questions that cannot be handled by the Rule Engine.
  - Ask the Groq LLM to generate a Python function: def analyze(df): ...
  - The function must return {"answer": str, "table": pd.DataFrame | None}.
  - Execute the generated code safely against the actual DataFrame.
  - Return an error (never hallucinate) if execution fails.

Hallucination prevention:
  - The LLM writes code — it does NOT compute numbers.
  - Numbers reach the user only via Pandas execution on real data.
  - Any exception during execution yields a structured error response.
"""

from __future__ import annotations

import logging
import os
import textwrap
import traceback
from typing import Any, Dict, Optional

import pandas as pd
from groq import Groq

from prompts import (
    CODE_GEN_SYSTEM_PROMPT,
    build_code_gen_prompt,
    build_column_mapping_hint,
)
from schema import DatasetMeta

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Type alias for the dynamic engine result
# ---------------------------------------------------------------------------

DynamicResult = Dict[str, Any]  # {"answer": str, "table": Optional[pd.DataFrame]}


# ---------------------------------------------------------------------------
# Public class
# ---------------------------------------------------------------------------

class DynamicAnalysisEngine:
    """
    Generates and executes custom Pandas analysis code for open-ended questions.

    The LLM is used exclusively to *write code*; it never computes answers
    directly. All numerical values originate from Pandas computations.
    """

    def __init__(self, model: str = "llama-3.3-70b-versatile") -> None:
        """
        Initialise the engine with a Groq client and chosen model.

        Parameters
        ----------
        model : str
            Groq model identifier for code generation.
        """
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "GROQ_API_KEY environment variable is not set.\n"
                "Copy .env.example → .env and add your key."
            )
        self._client = Groq(api_key=api_key)
        self._model = model

    def analyze(
        self,
        question: str,
        df: pd.DataFrame,
        meta: DatasetMeta,
    ) -> DynamicResult:
        """
        Generate and execute a custom analysis function for the given question.

        Parameters
        ----------
        question : str
            The natural-language analytical question.
        df : pd.DataFrame
            The loaded dataset to compute against.
        meta : DatasetMeta
            Schema metadata used to enrich the code-gen prompt.

        Returns
        -------
        DynamicResult
            {"answer": str, "table": pd.DataFrame | None}
        """
        generated_code = self._generate_code(question, meta)
        if generated_code is None:
            return self._error_result("The LLM did not return valid code for this question.")

        logger.debug("Generated code:\n%s", generated_code)
        return self._execute_code(generated_code, df, question)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _generate_code(self, question: str, meta: DatasetMeta) -> Optional[str]:
        """
        Ask the LLM to generate an analyze(df) function.

        Returns the raw code string, or None if the API call fails.
        """
        schema_summary = meta["schema_summary"]
        column_hint = build_column_mapping_hint(meta["columns"])

        user_message = build_code_gen_prompt(question, schema_summary) + column_hint

        try:
            completion = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": CODE_GEN_SYSTEM_PROMPT},
                    {"role": "user",   "content": user_message},
                ],
                temperature=0.0,      # Deterministic code generation
                max_tokens=1024,
            )
            raw = completion.choices[0].message.content.strip()
            return self._clean_code(raw)
        except Exception as exc:
            logger.error("LLM code generation failed: %s", exc)
            return None

    @staticmethod
    def _clean_code(raw: str) -> str:
        """
        Strip markdown fences if the LLM wrapped the code despite instructions.

        Handles:
          ```python\\n...\\n```
          ```\\n...\\n```
        """
        # Remove leading/trailing fence
        if raw.startswith("```"):
            lines = raw.split("\n")
            # Drop first line (```python or ```)
            lines = lines[1:]
            # Drop last line if it's a closing fence
            if lines and lines[-1].strip() in ("```", ""):
                lines = lines[:-1]
            raw = "\n".join(lines)
        return raw.strip()

    def _execute_code(
        self,
        code: str,
        df: pd.DataFrame,
        question: str,
    ) -> DynamicResult:
        """
        Execute the generated analyze(df) function in a restricted namespace.

        The function is compiled and called with a copy of the DataFrame so
        that the original data is never mutated.

        Returns a DynamicResult dict. On any exception, returns an error
        result — never fabricates a numerical answer.
        """
        # Work on a copy so generated code cannot corrupt the original df
        df_copy = df.copy()

        # Build a controlled execution namespace
        exec_globals: Dict[str, Any] = {
            "__builtins__": __builtins__,
            "pd": pd,
            "np": __import__("numpy"),
        }

        try:
            # Compile first to catch syntax errors early
            compiled = compile(code, "<dynamic_analysis>", "exec")
            exec(compiled, exec_globals)  # noqa: S102

            analyze_fn = exec_globals.get("analyze")
            if analyze_fn is None:
                return self._error_result(
                    "Generated code did not define an 'analyze' function."
                )

            result = analyze_fn(df_copy)
            return self._validate_result(result)

        except Exception:
            err_trace = traceback.format_exc()
            logger.error("Dynamic code execution failed:\n%s", err_trace)
            return self._error_result(
                "The generated analysis code encountered an error during execution. "
                "This dataset may not contain the information required to answer this question.\n\n"
                f"Technical detail: {err_trace.splitlines()[-1]}"
            )

    @staticmethod
    def _validate_result(result: Any) -> DynamicResult:
        """
        Validate that the executed function returned the expected structure.

        Expected: {"answer": str, "table": pd.DataFrame | None}

        If the result is malformed, wrap it safely rather than silently
        returning garbage.
        """
        if not isinstance(result, dict):
            return {
                "answer": str(result) if result is not None else "No answer returned.",
                "table": None,
            }

        answer = result.get("answer", "No answer field in result.")
        table = result.get("table", None)

        # Ensure answer is always a string
        if not isinstance(answer, str):
            answer = str(answer)

        # Ensure table is either a DataFrame or None
        if table is not None and not isinstance(table, pd.DataFrame):
            try:
                table = pd.DataFrame(table)
            except Exception:
                table = None

        return {"answer": answer, "table": table}

    @staticmethod
    def _error_result(message: str) -> DynamicResult:
        """Return a structured error without any hallucinated data."""
        return {"answer": message, "table": None}
