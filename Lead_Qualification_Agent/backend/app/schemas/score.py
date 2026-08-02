"""
score.py (schemas) — Pydantic schemas for Lead Score response.
"""

from pydantic import BaseModel
from datetime import datetime


class LeadScoreResponse(BaseModel):
    id: int
    lead_id: int
    profession_score: int
    goal_score: int
    timeline_score: int
    concern_score: int
    seriousness_score: int
    total_score: int
    classification: str  # HOT / WARM / COLD
    computed_at: datetime

    class Config:
        from_attributes = True
