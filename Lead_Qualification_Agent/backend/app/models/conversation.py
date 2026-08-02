"""
conversation.py — SQLAlchemy ORM model for AI Conversation messages.

Stores every message in the AI counselor conversation (Stage 6).
Each row is one message — either from 'user' or 'assistant'.
Full history is passed to Gemini for conversation memory.
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False)

    # ── Message ────────────────────────────────────────────────────────────────
    role = Column(String(20), nullable=False)   # 'user' or 'assistant'
    content = Column(Text, nullable=False)

    # ── AI Metadata (for assistant messages only) ──────────────────────────────
    detected_intent = Column(String(50), nullable=True)         # Exploring / Interested / Fee Negotiation / Purchase Ready / Human Assistance Needed
    recommended_course = Column(String(100), nullable=True)     # Course name if recommended
    should_escalate = Column(Integer, default=0)                # 0 or 1 (SQLite has no Boolean)
    escalation_reason = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    # ── Relationship ───────────────────────────────────────────────────────────
    lead = relationship("Lead", back_populates="conversations")

    def __repr__(self) -> str:
        return f"<Conversation(lead_id={self.lead_id}, role='{self.role}', intent='{self.detected_intent}')>"
