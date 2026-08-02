"""
escalation.py (API) — Route handlers for escalation management (Stage 7).

Endpoints:
    GET  /api/leads/{id}/escalation  → Get escalation status for a lead
    POST /api/leads/{id}/escalate    → Manually escalate a lead
    GET  /api/escalations            → List all escalated leads (for admin)
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.models.lead import Lead
from app.models.escalation import Escalation
from app.services.escalation_service import create_escalation, get_escalation_for_lead, resolve_escalation
from app.schemas.escalation import ManualEscalationRequest

router = APIRouter(tags=["Escalation"])


@router.get("/api/leads/{lead_id}/escalation")
def get_escalation(lead_id: int, db: Session = Depends(get_db)):
    """Get the escalation record for a specific lead."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead {lead_id} not found")

    escalation = get_escalation_for_lead(lead_id, db)
    if not escalation:
        return {"escalated": False, "lead_id": lead_id}

    return {
        "escalated": True,
        "lead_id": lead_id,
        "lead_name": lead.full_name,
        "escalation": {
            "id": escalation.id,
            "reason": escalation.reason,
            "trigger_intent": escalation.trigger_intent,
            "status": escalation.status,
            "escalated_at": escalation.escalated_at.isoformat(),
            "resolved_at": escalation.resolved_at.isoformat() if escalation.resolved_at else None,
        },
    }


@router.post("/api/leads/{lead_id}/escalate")
def manual_escalate(
    lead_id: int,
    payload: ManualEscalationRequest,
    db: Session = Depends(get_db),
):
    """Manually escalate a lead to a human counselor."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead {lead_id} not found")

    escalation = create_escalation(lead_id, payload.reason, payload.trigger_intent, db)

    return {
        "message": f"Lead {lead.full_name} has been escalated successfully.",
        "escalation": {
            "id": escalation.id,
            "reason": escalation.reason,
            "trigger_intent": escalation.trigger_intent,
            "status": escalation.status,
            "escalated_at": escalation.escalated_at.isoformat(),
        },
    }


@router.get("/api/escalations")
def list_all_escalations(db: Session = Depends(get_db)):
    """List all escalated leads — used in admin dashboard."""
    escalations = (
        db.query(Escalation)
        .order_by(Escalation.escalated_at.desc())
        .all()
    )

    result = []
    for esc in escalations:
        lead = db.query(Lead).filter(Lead.id == esc.lead_id).first()
        result.append({
            "id": esc.id,
            "lead_id": esc.lead_id,
            "lead_name": lead.full_name if lead else "Unknown",
            "lead_email": lead.email if lead else "",
            "reason": esc.reason,
            "trigger_intent": esc.trigger_intent,
            "status": esc.status,
            "escalated_at": esc.escalated_at.isoformat(),
        })

    return {"total": len(result), "escalations": result}


@router.patch("/api/leads/{lead_id}/escalation/resolve")
def resolve_lead_escalation(lead_id: int, db: Session = Depends(get_db)):
    """Mark an escalation as resolved."""
    escalation = resolve_escalation(lead_id, db)
    if not escalation:
        raise HTTPException(status_code=404, detail="No escalation found for this lead.")

    return {"message": "Escalation resolved", "status": escalation.status}
