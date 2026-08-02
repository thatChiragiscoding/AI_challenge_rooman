"""
followup.py (API) — Route handlers for follow-up generation and retrieval (Stage 8).

Endpoints:
    POST /api/leads/{id}/followup  → Generate a template-based follow-up message
    GET  /api/leads/{id}/followup  → Retrieve existing follow-up for a lead

⚠️ NO AI USED HERE — Follow-up messages are template-based.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.lead import Lead
from app.models.score import LeadScore
from app.services.followup_service import generate_followup, get_followup_for_lead

router = APIRouter(prefix="/api/leads", tags=["Follow-up"])


@router.post("/{lead_id}/followup")
def create_followup(
    lead_id: int,
    channel: str = "email",
    db: Session = Depends(get_db),
):
    """
    Stage 8: Generate a template-based follow-up message for the lead.
    
    Requires lead to be scored/classified first.
    Uses HOT/WARM/COLD template based on classification.
    No AI — purely deterministic.
    """
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead {lead_id} not found")

    score = db.query(LeadScore).filter(LeadScore.lead_id == lead_id).first()
    if not score:
        raise HTTPException(
            status_code=400,
            detail="Lead must be qualified and scored before generating a follow-up."
        )

    followup = generate_followup(lead, score.classification, channel, db)

    return {
        "message": "Follow-up generated successfully",
        "lead_name": lead.full_name,
        "classification": score.classification,
        "followup": {
            "id": followup.id,
            "message": followup.message,
            "template_used": followup.template_used,
            "channel": followup.channel,
            "status": followup.status,
            "generated_at": followup.generated_at.isoformat(),
        },
    }


@router.get("/{lead_id}/followup")
def get_followup(lead_id: int, db: Session = Depends(get_db)):
    """Get existing follow-up message for a lead."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead {lead_id} not found")

    followup = get_followup_for_lead(lead_id, db)
    if not followup:
        raise HTTPException(
            status_code=404,
            detail="No follow-up generated yet for this lead."
        )

    return {
        "lead_id": lead_id,
        "lead_name": lead.full_name,
        "followup": {
            "id": followup.id,
            "message": followup.message,
            "template_used": followup.template_used,
            "channel": followup.channel,
            "status": followup.status,
            "generated_at": followup.generated_at.isoformat(),
        },
    }
