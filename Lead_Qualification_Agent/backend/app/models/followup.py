"""
followup.py — SQLAlchemy ORM model for generated follow-up messages.

Stores the template-based follow-up message generated after the AI conversation.
No AI used here — purely rule/template-based generation (Stage 8).
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class FollowUp(Base):
    __tablename__ = "followups"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), unique=True, nullable=False)

    message = Column(Text, nullable=False)          # The generated follow-up message
    template_used = Column(String(10), nullable=False)  # HOT / WARM / COLD
    channel = Column(String(20), default="email")   # email / whatsapp / sms (future)
    status = Column(String(20), default="pending")  # pending / sent / delivered

    generated_at = Column(DateTime, default=datetime.utcnow)
    sent_at = Column(DateTime, nullable=True)

    # ── Relationship ───────────────────────────────────────────────────────────
    lead = relationship("Lead", back_populates="followup")

    def __repr__(self) -> str:
        return f"<FollowUp(lead_id={self.lead_id}, template='{self.template_used}', status='{self.status}')>"
