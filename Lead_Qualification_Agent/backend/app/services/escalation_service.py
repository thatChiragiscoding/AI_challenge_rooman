"""
escalation_service.py — Escalation logic for high-value and high-intent leads (Stage 7).

⚠️ NO AI USED HERE — Escalation is triggered by AI-detected intent signals,
but the actual escalation creation is deterministic logic.

Intents that trigger escalation:
- Purchase Ready
- Fee Negotiation
- Human Assistance Needed
"""

from typing import Optional, Set
from sqlalchemy.orm import Session

from app.models.escalation import Escalation
from app.models.lead import Lead


# These intents automatically trigger escalation
ESCALATION_TRIGGERS: Set[str] = {
    "Purchase Ready",
    "Fee Negotiation",
    "Human Assistance Needed",
}


def should_escalate(intent: str) -> bool:
    """
    Determine if an intent warrants escalation to a human counselor.
    Pure deterministic logic — no AI.
    """
    return intent in ESCALATION_TRIGGERS


def create_escalation(
    lead_id: int,
    reason: str,
    trigger_intent: str,
    db: Session,
) -> Escalation:
    """
    Create an escalation record for a lead.
    If escalation already exists, update the reason and intent.

    Args:
        lead_id: Lead's database ID
        reason: Explanation of why escalation was triggered
        trigger_intent: The intent that caused the escalation
        db: Database session
    """
    existing = db.query(Escalation).filter(Escalation.lead_id == lead_id).first()
    if existing:
        # Update with the latest intent/reason (might be a stronger signal)
        existing.reason = reason
        existing.trigger_intent = trigger_intent
        existing.status = "pending"
        db.commit()
        db.refresh(existing)
        return existing

    escalation = Escalation(
        lead_id=lead_id,
        reason=reason,
        trigger_intent=trigger_intent,
        status="pending",
    )
    db.add(escalation)
    db.commit()
    db.refresh(escalation)
    return escalation


def get_escalation_for_lead(lead_id: int, db: Session) -> Optional[Escalation]:
    """Retrieve escalation record for a lead."""
    return db.query(Escalation).filter(Escalation.lead_id == lead_id).first()


def resolve_escalation(lead_id: int, db: Session) -> Optional[Escalation]:
    """Mark an escalation as resolved (for human counselor workflow)."""
    from datetime import datetime
    escalation = get_escalation_for_lead(lead_id, db)
    if escalation:
        escalation.status = "resolved"
        escalation.resolved_at = datetime.utcnow()
        db.commit()
        db.refresh(escalation)
    return escalation
