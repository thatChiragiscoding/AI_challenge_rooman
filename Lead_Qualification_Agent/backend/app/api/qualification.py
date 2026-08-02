"""
qualification.py (API) — Route handler for MCQ form submission and scoring.

Endpoints:
    POST /api/leads/{id}/qualify  → Submit MCQ answers, compute score, classify lead
    GET  /api/leads/{id}/score    → Retrieve stored score and classification
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.lead import Lead
from app.models.qualification import Qualification
from app.models.score import LeadScore
from app.schemas.qualification import QualificationSubmit, QualificationResponse
from app.schemas.score import LeadScoreResponse
from app.services.scoring_service import score_and_classify_lead

router = APIRouter(prefix="/api/leads", tags=["Qualification"])


@router.post("/{lead_id}/qualify")
def submit_qualification(
    lead_id: int,
    payload: QualificationSubmit,
    db: Session = Depends(get_db),
):
    """
    Stage 3 + 4 + 5: Submit MCQ answers, run rule-based scoring, classify lead.
    
    Flow:
    1. Validate lead exists
    2. Save qualification answers (no AI)
    3. Run scoring engine (no AI, deterministic)
    4. Classify as HOT/WARM/COLD (no AI, threshold-based)
    5. Return score breakdown and classification
    """
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead {lead_id} not found")

    # Upsert qualification record
    existing_qual = db.query(Qualification).filter(Qualification.lead_id == lead_id).first()
    if existing_qual:
        existing_qual.profession = payload.profession
        existing_qual.primary_goal = payload.primary_goal
        existing_qual.start_timeline = payload.start_timeline
        existing_qual.main_concern = payload.main_concern
        existing_qual.seriousness_level = payload.seriousness_level
        db.commit()
        db.refresh(existing_qual)
        qualification = existing_qual
    else:
        qualification = Qualification(
            lead_id=lead_id,
            profession=payload.profession,
            primary_goal=payload.primary_goal,
            start_timeline=payload.start_timeline,
            main_concern=payload.main_concern,
            seriousness_level=payload.seriousness_level,
        )
        db.add(qualification)
        db.commit()
        db.refresh(qualification)

    # Run rule-based scoring engine
    lead_score = score_and_classify_lead(lead_id, qualification, db)

    return {
        "message": f"Qualification completed. {lead.full_name} is classified as a {lead_score.classification} LEAD.",
        "qualification": {
            "profession": qualification.profession,
            "primary_goal": qualification.primary_goal,
            "start_timeline": qualification.start_timeline,
            "main_concern": qualification.main_concern,
            "seriousness_level": qualification.seriousness_level,
        },
        "score": {
            "profession_score": lead_score.profession_score,
            "goal_score": lead_score.goal_score,
            "timeline_score": lead_score.timeline_score,
            "concern_score": lead_score.concern_score,
            "seriousness_score": lead_score.seriousness_score,
            "total_score": lead_score.total_score,
            "classification": lead_score.classification,
        },
    }


@router.get("/{lead_id}/score")
def get_score(lead_id: int, db: Session = Depends(get_db)):
    """
    Retrieve the stored lead score and classification.
    Returns 404 if the lead hasn't been qualified yet.
    """
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead {lead_id} not found")

    score = db.query(LeadScore).filter(LeadScore.lead_id == lead_id).first()
    if not score:
        raise HTTPException(
            status_code=404,
            detail="Lead has not been scored yet. Complete the qualification form first."
        )

    return {
        "lead_id": lead_id,
        "lead_name": lead.full_name,
        "total_score": score.total_score,
        "classification": score.classification,
        "breakdown": {
            "profession_score": score.profession_score,
            "goal_score": score.goal_score,
            "timeline_score": score.timeline_score,
            "concern_score": score.concern_score,
            "seriousness_score": score.seriousness_score,
        },
        "computed_at": score.computed_at.isoformat(),
    }
