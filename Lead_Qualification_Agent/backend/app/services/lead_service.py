"""
lead_service.py — Lead CRUD operations and status resolution.

Handles retrieval of leads with their computed status fields.
No business logic here — pure data access layer.
"""

from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.lead import Lead
from app.models.score import LeadScore
from app.models.conversation import Conversation
from app.schemas.lead import LeadListItem


def get_lead_by_id(lead_id: int, db: Session) -> Optional[Lead]:
    """Fetch a lead by ID. Returns None if not found."""
    return db.query(Lead).filter(Lead.id == lead_id).first()


def get_all_leads(db: Session) -> List[LeadListItem]:
    """
    Fetch all leads with their status flags and classification.
    Returns lightweight list items (no heavy nested relationships).
    """
    leads = db.query(Lead).all()
    result = []

    for lead in leads:
        score = db.query(LeadScore).filter(LeadScore.lead_id == lead.id).first()
        msg_count = db.query(Conversation).filter(Conversation.lead_id == lead.id).count()

        item = LeadListItem(
            id=lead.id,
            full_name=lead.full_name,
            email=lead.email,
            mobile_number=lead.mobile_number,
            lead_source=lead.lead_source,
            created_at=lead.created_at,
            is_qualified=lead.qualification is not None,
            is_scored=score is not None,
            has_conversation=msg_count > 0,
            is_escalated=lead.escalation is not None,
            has_followup=lead.followup is not None,
            classification=score.classification if score else None,
            total_score=score.total_score if score else None,
        )
        result.append(item)

    return result


def get_lead_detail(lead_id: int, db: Session) -> Optional[dict]:
    """
    Fetch a single lead with all related data for the detail page.
    """
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        return None

    score = db.query(LeadScore).filter(LeadScore.lead_id == lead_id).first()
    msg_count = db.query(Conversation).filter(Conversation.lead_id == lead_id).count()

    return {
        "lead": lead,
        "is_qualified": lead.qualification is not None,
        "is_scored": score is not None,
        "has_conversation": msg_count > 0,
        "is_escalated": lead.escalation is not None,
        "has_followup": lead.followup is not None,
        "classification": score.classification if score else None,
        "total_score": score.total_score if score else None,
    }
