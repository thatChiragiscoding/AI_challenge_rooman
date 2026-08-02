"""
dashboard.py (API) — Route handler for admin analytics dashboard (Stage Critical Improvement 3).

Endpoints:
    GET /api/dashboard/stats  → Aggregate analytics for the admin dashboard

⚠️ NO AI USED HERE — All analytics are computed via SQL aggregations.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.database import get_db
from app.models.lead import Lead
from app.models.score import LeadScore
from app.models.conversation import Conversation
from app.models.escalation import Escalation
from app.models.followup import FollowUp

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """
    Compute and return aggregate analytics for the admin dashboard.
    
    All computations are done via SQL queries — no AI.
    Returns counts, breakdowns by source and classification.
    """
    total_leads = db.query(func.count(Lead.id)).scalar() or 0

    # Classification counts (only leads that have been scored)
    hot_leads = db.query(func.count(LeadScore.id)).filter(LeadScore.classification == "HOT").scalar() or 0
    warm_leads = db.query(func.count(LeadScore.id)).filter(LeadScore.classification == "WARM").scalar() or 0
    cold_leads = db.query(func.count(LeadScore.id)).filter(LeadScore.classification == "COLD").scalar() or 0

    # Leads not yet qualified
    qualified_count = db.query(func.count(LeadScore.id)).scalar() or 0
    unqualified_leads = total_leads - qualified_count

    # Escalated leads
    escalated_leads = db.query(func.count(Escalation.id)).scalar() or 0

    # Active conversations (leads with at least one conversation message)
    active_conversations = (
        db.query(func.count(func.distinct(Conversation.lead_id))).scalar() or 0
    )

    total_messages = db.query(func.count(Conversation.id)).scalar() or 0

    # Follow-ups pending (status = 'pending')
    followups_pending = (
        db.query(func.count(FollowUp.id)).filter(FollowUp.status == "pending").scalar() or 0
    )

    # Lead source breakdown
    source_rows = (
        db.query(Lead.lead_source, func.count(Lead.id).label("count"))
        .group_by(Lead.lead_source)
        .all()
    )
    lead_source_breakdown = [{"source": row[0], "count": row[1]} for row in source_rows]

    # Classification breakdown
    classification_breakdown = [
        {"classification": "HOT", "count": hot_leads},
        {"classification": "WARM", "count": warm_leads},
        {"classification": "COLD", "count": cold_leads},
        {"classification": "Unqualified", "count": unqualified_leads},
    ]

    return {
        "total_leads": total_leads,
        "hot_leads": hot_leads,
        "warm_leads": warm_leads,
        "cold_leads": cold_leads,
        "unqualified_leads": unqualified_leads,
        "escalated_leads": escalated_leads,
        "active_conversations": active_conversations,
        "followups_pending": followups_pending,
        "total_conversations": total_messages,
        "lead_source_breakdown": lead_source_breakdown,
        "classification_breakdown": classification_breakdown,
    }
