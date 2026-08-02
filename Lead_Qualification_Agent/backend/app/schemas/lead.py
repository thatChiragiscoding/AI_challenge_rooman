"""
lead.py (schemas) — Pydantic v2 schemas for Lead API request/response validation.
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class LeadBase(BaseModel):
    full_name: str
    email: str
    mobile_number: str
    lead_source: str


class LeadListItem(BaseModel):
    """Lightweight lead summary for list views."""
    id: int
    full_name: str
    email: str
    mobile_number: str
    lead_source: str
    created_at: datetime
    is_qualified: bool = False
    is_scored: bool = False
    has_conversation: bool = False
    is_escalated: bool = False
    has_followup: bool = False
    classification: Optional[str] = None  # HOT / WARM / COLD
    total_score: Optional[int] = None

    model_config = {"from_attributes": True}
