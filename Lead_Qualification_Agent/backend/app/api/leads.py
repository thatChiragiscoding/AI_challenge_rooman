"""
leads.py (API) — Route handlers for lead retrieval and profile endpoints.

Endpoints:
    GET  /api/leads          → List all leads with status summary
    GET  /api/leads/{id}     → Get single lead detail with all relationships
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.models.lead import Lead
from app.models.score import LeadScore
from app.models.conversation import Conversation
from app.schemas.lead import LeadListItem
from app.services import lead_service

router = APIRouter(prefix="/api/leads", tags=["Leads"])


@router.get("", response_model=List[LeadListItem])
def list_leads(db: Session = Depends(get_db)):
    """
    List all 20 leads with computed status flags and classification.
    Used by the Leads List page and the Dashboard table.
    """
    return lead_service.get_all_leads(db)


@router.get("/{lead_id}", response_model=dict)
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    """
    Get full lead detail including qualification, score, escalation, and follow-up data.
    Used by the Lead Detail page.
    """
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead with id={lead_id} not found")

    score = db.query(LeadScore).filter(LeadScore.lead_id == lead_id).first()
    msg_count = db.query(Conversation).filter(Conversation.lead_id == lead_id).count()

    return {
        "id": lead.id,
        "full_name": lead.full_name,
        "email": lead.email,
        "mobile_number": lead.mobile_number,
        "lead_source": lead.lead_source,
        "created_at": lead.created_at.isoformat(),
        "is_qualified": lead.qualification is not None,
        "is_scored": score is not None,
        "has_conversation": msg_count > 0,
        "is_escalated": lead.escalation is not None,
        "has_followup": lead.followup is not None,
        "qualification": {
            "id": lead.qualification.id,
            "profession": lead.qualification.profession,
            "primary_goal": lead.qualification.primary_goal,
            "start_timeline": lead.qualification.start_timeline,
            "main_concern": lead.qualification.main_concern,
            "seriousness_level": lead.qualification.seriousness_level,
            "submitted_at": lead.qualification.submitted_at.isoformat(),
        } if lead.qualification else None,
        "score": {
            "profession_score": score.profession_score,
            "goal_score": score.goal_score,
            "timeline_score": score.timeline_score,
            "concern_score": score.concern_score,
            "seriousness_score": score.seriousness_score,
            "total_score": score.total_score,
            "classification": score.classification,
            "computed_at": score.computed_at.isoformat(),
        } if score else None,
        "escalation": {
            "id": lead.escalation.id,
            "reason": lead.escalation.reason,
            "trigger_intent": lead.escalation.trigger_intent,
            "status": lead.escalation.status,
            "escalated_at": lead.escalation.escalated_at.isoformat(),
        } if lead.escalation else None,
        "followup": {
            "id": lead.followup.id,
            "message": lead.followup.message,
            "template_used": lead.followup.template_used,
            "channel": lead.followup.channel,
            "status": lead.followup.status,
            "generated_at": lead.followup.generated_at.isoformat(),
        } if lead.followup else None,
    }
