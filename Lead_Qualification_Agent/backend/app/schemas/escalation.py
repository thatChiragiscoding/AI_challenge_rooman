"""
escalation.py (schemas) — Pydantic schemas for escalation records.
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class EscalationResponse(BaseModel):
    id: int
    lead_id: int
    reason: str
    trigger_intent: str
    status: str  # pending / assigned / resolved
    escalated_at: datetime
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ManualEscalationRequest(BaseModel):
    reason: str
    trigger_intent: str = "Manual"
