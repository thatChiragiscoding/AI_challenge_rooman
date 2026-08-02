"""
score.py — SQLAlchemy ORM model for Lead Score and Classification.

Stores computed score from the rule-based scoring engine (Stage 4)
and the resulting Hot/Warm/Cold classification (Stage 5).
"""

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class LeadScore(Base):
    __tablename__ = "lead_scores"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), unique=True, nullable=False)

    # ── Scoring Breakdown ──────────────────────────────────────────────────────
    profession_score = Column(Integer, nullable=False, default=0)
    goal_score = Column(Integer, nullable=False, default=0)
    timeline_score = Column(Integer, nullable=False, default=0)
    concern_score = Column(Integer, nullable=False, default=0)
    seriousness_score = Column(Integer, nullable=False, default=0)
    total_score = Column(Integer, nullable=False, default=0)

    # ── Classification ─────────────────────────────────────────────────────────
    classification = Column(String(10), nullable=False)  # HOT / WARM / COLD

    computed_at = Column(DateTime, default=datetime.utcnow)

    # ── Relationship ───────────────────────────────────────────────────────────
    lead = relationship("Lead", back_populates="score")

    def __repr__(self) -> str:
        return f"<LeadScore(lead_id={self.lead_id}, total={self.total_score}, class='{self.classification}')>"
