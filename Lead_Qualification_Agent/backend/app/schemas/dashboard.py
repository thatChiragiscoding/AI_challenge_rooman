"""
dashboard.py (schemas) — Pydantic schemas for dashboard analytics API.
"""

from pydantic import BaseModel
from typing import List


class LeadSourceStat(BaseModel):
    source: str
    count: int


class ClassificationStat(BaseModel):
    classification: str
    count: int


class DashboardStats(BaseModel):
    total_leads: int
    hot_leads: int
    warm_leads: int
    cold_leads: int
    unqualified_leads: int
    escalated_leads: int
    active_conversations: int
    followups_pending: int
    total_conversations: int
    lead_source_breakdown: List[LeadSourceStat]
    classification_breakdown: List[ClassificationStat]
