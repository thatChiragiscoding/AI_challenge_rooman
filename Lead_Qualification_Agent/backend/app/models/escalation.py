"""
escalation.py — SQLAlchemy ORM model for lead escalation records.

Created when AI detects Purchase Ready, Fee Negotiation, or Human Assistance intent.
One-to-one with Lead.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class Escalation(Base):
    __tablename__ = "escalations"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), unique=True, nullable=False)

    reason = Column(Text, nullable=False)           # AI-detected reason for escalation
    trigger_intent = Column(String(50), nullable=False)  # The intent that caused escalation
    status = Column(String(20), default="pending")  # pending / assigned / resolved

    escalated_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    # ── Relationship ───────────────────────────────────────────────────────────
    lead = relationship("Lead", back_populates="escalation")

    def __repr__(self) -> str:
        return f"<Escalation(lead_id={self.lead_id}, intent='{self.trigger_intent}', status='{self.status}')>"
