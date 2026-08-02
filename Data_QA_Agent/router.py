"""
router.py
---------
Component 2 — AI Intent Router

Responsibilities:
  - Accept a natural-language question and the dataset schema.
  - Call the Groq LLM to classify the question into one of two paths:
      RULE_BASED      → delegate to the Rule Engine
      DYNAMIC_ANALYSIS → delegate to the Dynamic Analysis Engine
  - Parse and validate the LLM JSON response.
  - Return a structured RouteDecision.

The LLM is FORBIDDEN from computing answers here — it only labels intent.
"""

from __future__ import annotations

import json
import logging
import os
import re
from typing import Literal, Optional, TypedDict

from groq import Groq

from prompts import ROUTER_SYSTEM_PROMPT, build_router_prompt
from schema import DatasetMeta

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Type definitions
# ---------------------------------------------------------------------------

ExecutionPath = Literal["RULE_BASED", "DYNAMIC_ANALYSIS"]

VALID_RULE_KEYS = {
    "total_revenue",
    "total_profit",
    "total_units_sold",
    "total_orders",
    "avg_order_value",
    "highest_revenue_item",
    "highest_revenue_region",
    "highest_profit_margin_item",
    "highest_revenue_order",
    "online_vs_offline",
}


class RouteDecision(TypedDict):
    """Structured result from the AI Intent Router."""
    path: ExecutionPath
    rule_key: Optional[str]  # Only set when path == "RULE_BASED"
    reasoning: str           # Short explanation from the LLM


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

class IntentRouter:
    """
    Routes a natural-language question to either the Rule Engine
    or the Dynamic Analysis Engine by consulting the Groq LLM.

    The LLM here performs classification only — never computation.
    """

    def __init__(self, model: str = "llama-3.3-70b-versatile") -> None:
        """
        Initialise the router with a Groq client and chosen model.

        Parameters
        ----------
        model : str
            The Groq model identifier to use for intent classification.
        """
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "GROQ_API_KEY environment variable is not set.\n"
                "Copy .env.example → .env and add your key."
            )
        self._client = Groq(api_key=api_key)
        self._model = model

    def route(self, question: str, meta: DatasetMeta) -> RouteDecision:
        """
        Classify a user question into an execution path.

        Parameters
        ----------
        question : str
            The raw natural-language question from the user.
        meta : DatasetMeta
            Dataset metadata (used to enrich the prompt context).

        Returns
        -------
        RouteDecision
            A dict containing path, optional rule_key, and reasoning.
        """
        user_message = build_router_prompt(question)
        logger.debug("Router prompt → %s", user_message)

        raw_response = self._call_llm(user_message)
        logger.debug("Router raw response → %s", raw_response)

        decision = self._parse_response(raw_response, question)
        logger.info(
            "Routed '%s' → %s (rule_key=%s)",
            question[:60],
            decision["path"],
            decision.get("rule_key"),
        )
        return decision

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _call_llm(self, user_message: str) -> str:
        """
        Send the classification request to the Groq API.

        Returns the raw string content of the model reply.
        """
        completion = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": ROUTER_SYSTEM_PROMPT},
                {"role": "user",   "content": user_message},
            ],
            temperature=0.0,        # Deterministic classification
            max_tokens=256,
            response_format={"type": "json_object"},
        )
        return completion.choices[0].message.content.strip()

    def _parse_response(self, raw: str, original_question: str) -> RouteDecision:
        """
        Parse the JSON returned by the LLM and validate its structure.

        Falls back to DYNAMIC_ANALYSIS if the response is malformed.
        """
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            # Try to extract JSON from within text (defensive)
            match = re.search(r"\{.*?\}", raw, re.DOTALL)
            if match:
                try:
                    data = json.loads(match.group())
                except json.JSONDecodeError:
                    return self._fallback_decision("Router returned unparseable JSON.")
            else:
                return self._fallback_decision("Router returned unparseable JSON.")

        path = data.get("path", "DYNAMIC_ANALYSIS").upper()
        if path not in ("RULE_BASED", "DYNAMIC_ANALYSIS"):
            path = "DYNAMIC_ANALYSIS"

        rule_key = data.get("rule_key")
        if path == "RULE_BASED" and rule_key not in VALID_RULE_KEYS:
            logger.warning("Unknown rule_key '%s' — falling back to DYNAMIC_ANALYSIS", rule_key)
            path = "DYNAMIC_ANALYSIS"
            rule_key = None

        reasoning = data.get("reasoning", "No reasoning provided.")

        return RouteDecision(path=path, rule_key=rule_key, reasoning=reasoning)  # type: ignore[misc]

    @staticmethod
    def _fallback_decision(reason: str) -> RouteDecision:
        """Return a safe fallback decision when routing fails."""
        return RouteDecision(  # type: ignore[misc]
            path="DYNAMIC_ANALYSIS",
            rule_key=None,
            reasoning=reason,
        )
