"""
followup.py (schemas) — Pydantic schemas for follow-up messages.
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class FollowUpResponse(BaseModel):
    id: int
    lead_id: int
    message: str
    template_used: str  # HOT / WARM / COLD
    channel: str
    status: str  # pending / sent / delivered
    generated_at: datetime
    sent_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class FollowUpGenerateRequest(BaseModel):
    channel: str = "email"  # email / whatsapp / sms
