# backend/app/models/__init__.py
# Re-export all models so they can be imported from app.models

from app.models.lead import Lead
from app.models.qualification import Qualification
from app.models.score import LeadScore
from app.models.conversation import Conversation
from app.models.escalation import Escalation
from app.models.followup import FollowUp

__all__ = ["Lead", "Qualification", "LeadScore", "Conversation", "Escalation", "FollowUp"]
