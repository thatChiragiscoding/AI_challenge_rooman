"""
scoring_service.py — Rule-based lead scoring engine (Stage 4 & 5).

⚠️ NO AI USED HERE — All logic is deterministic.

Computes a numeric score from MCQ answers and classifies the lead as HOT/WARM/COLD.
This module is intentionally pure deterministic logic — AI is explicitly forbidden here.
"""

from typing import Tuple
from sqlalchemy.orm import Session

from app.models.qualification import Qualification
from app.models.score import LeadScore


# ── Scoring Tables ──────────────────────────────────────────────────────────────
# Each dict maps the MCQ option string to its point value.
# Total max score = 20 + 30 + 30 + 20 + 30 = 130

PROFESSION_SCORES: dict[str, int] = {
    "Student": 10,
    "Working Professional": 15,
    "Freelancer": 12,
    "Business Owner": 20,
}

GOAL_SCORES: dict[str, int] = {
    "Get a Job": 30,
    "Career Switch": 25,
    "Grow Business": 20,
    "Start Freelancing": 15,
}

TIMELINE_SCORES: dict[str, int] = {
    "Immediately": 30,
    "Within 1 Month": 20,
    "Within 3 Months": 10,
    "Just Exploring": 5,
}

CONCERN_SCORES: dict[str, int] = {
    "Job Opportunities": 20,
    "Course Fees": 15,
    "Need More Information": 10,
    "Time Availability": 10,
}

SERIOUSNESS_SCORES: dict[str, int] = {
    "Ready To Join": 30,
    "Need Counseling": 20,
    "Comparing Institutes": 10,
    "Just Browsing": 5,
}

# ── Classification Thresholds ───────────────────────────────────────────────────
HOT_THRESHOLD = 80
WARM_THRESHOLD = 50


def compute_score(qualification: Qualification) -> Tuple[dict, int, str]:
    """
    Given a Qualification record, compute individual and total scores,
    and determine the lead classification.

    Returns:
        Tuple of (score_breakdown_dict, total_score, classification)
    """
    profession_score = PROFESSION_SCORES.get(qualification.profession, 0)
    goal_score = GOAL_SCORES.get(qualification.primary_goal, 0)
    timeline_score = TIMELINE_SCORES.get(qualification.start_timeline, 0)
    concern_score = CONCERN_SCORES.get(qualification.main_concern, 0)
    seriousness_score = SERIOUSNESS_SCORES.get(qualification.seriousness_level, 0)

    total_score = (
        profession_score
        + goal_score
        + timeline_score
        + concern_score
        + seriousness_score
    )

    classification = classify_lead(total_score)

    breakdown = {
        "profession_score": profession_score,
        "goal_score": goal_score,
        "timeline_score": timeline_score,
        "concern_score": concern_score,
        "seriousness_score": seriousness_score,
        "total_score": total_score,
    }

    return breakdown, total_score, classification


def classify_lead(total_score: int) -> str:
    """
    Classify lead based on total score.
    No AI — pure rule-based threshold classification.

    HOT  > 80
    WARM 50–80
    COLD < 50
    """
    if total_score > HOT_THRESHOLD:
        return "HOT"
    elif total_score >= WARM_THRESHOLD:
        return "WARM"
    else:
        return "COLD"


def score_and_classify_lead(lead_id: int, qualification: Qualification, db: Session) -> LeadScore:
    """
    Run the scoring engine for a lead and persist the result.
    Replaces any existing score record for the lead.

    Args:
        lead_id: The lead's ID
        qualification: The qualification ORM object
        db: Database session

    Returns:
        The persisted LeadScore ORM object
    """
    breakdown, total_score, classification = compute_score(qualification)

    # Upsert: replace existing score if present
    existing_score = db.query(LeadScore).filter(LeadScore.lead_id == lead_id).first()
    if existing_score:
        for key, value in breakdown.items():
            setattr(existing_score, key, value)
        existing_score.classification = classification
        db.commit()
        db.refresh(existing_score)
        return existing_score

    lead_score = LeadScore(
        lead_id=lead_id,
        classification=classification,
        **breakdown,
    )
    db.add(lead_score)
    db.commit()
    db.refresh(lead_score)
    return lead_score
