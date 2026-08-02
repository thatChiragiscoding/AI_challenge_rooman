"""
conversation.py (schemas) — Pydantic schemas for AI chat messages.
"""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ChatMessageRequest(BaseModel):
    """Request: user sends a message to the AI counselor."""
    message: str


class ChatMessageResponse(BaseModel):
    """Single message in the conversation."""
    id: int
    lead_id: int
    role: str  # 'user' or 'assistant'
    content: str
    detected_intent: Optional[str] = None
    recommended_course: Optional[str] = None
    should_escalate: bool = False
    escalation_reason: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationHistoryResponse(BaseModel):
    """Full conversation history for a lead."""
    lead_id: int
    lead_name: str
    messages: List[ChatMessageResponse]
    total_messages: int
    last_intent: Optional[str] = None
