"""
lead.py — SQLAlchemy ORM model for the Leads table.

Represents a pre-existing lead in the institute database.
Leads are seeded from seed.py and are NOT created by users of this system.
"""

from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class Lead(Base):
    __tablename__ = "leads"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    mobile_number = Column(String(15), nullable=False)
    lead_source = Column(String(50), nullable=False)  # Meta Ads, Google Ads, etc.
    created_at = Column(DateTime, default=datetime.utcnow)

    # ── Relationships ──────────────────────────────────────────────────────────
    qualification = relationship("Qualification", back_populates="lead", uselist=False)
    score = relationship("LeadScore", back_populates="lead", uselist=False)
    conversations = relationship("Conversation", back_populates="lead", order_by="Conversation.created_at")
    escalation = relationship("Escalation", back_populates="lead", uselist=False)
    followup = relationship("FollowUp", back_populates="lead", uselist=False)

    def __repr__(self) -> str:
        return f"<Lead(id={self.id}, name='{self.full_name}', source='{self.lead_source}')>"
