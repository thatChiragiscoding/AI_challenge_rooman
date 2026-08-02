"""
chat.py (API) — Route handlers for the AI counselor conversation (Stage 6).

Endpoints:
    POST /api/leads/{id}/chat          → Send message to AI counselor
    GET  /api/leads/{id}/conversation  → Get full conversation history
    POST /api/leads/{id}/chat/start    → Initialize conversation with greeting
"""

import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.models.lead import Lead
from app.models.conversation import Conversation
from app.models.escalation import Escalation
from app.schemas.conversation import ChatMessageRequest, ChatMessageResponse, ConversationHistoryResponse
from app.services.ai_service import get_ai_counselor_response, generate_initial_greeting
from app.services.escalation_service import should_escalate, create_escalation

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/leads", tags=["AI Chat"])


@router.post("/{lead_id}/chat/start")
def start_conversation(lead_id: int, db: Session = Depends(get_db)):
    """
    Stage 2: Initiate contact with the lead.
    Creates the first greeting message from the AI counselor.
    Idempotent — won't create duplicate greeting if conversation already started.
    """
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead {lead_id} not found")

    # Check if conversation already started
    existing = db.query(Conversation).filter(Conversation.lead_id == lead_id).first()
    if existing:
        return {"message": "Conversation already started", "already_started": True}

    # Check qualification is done before starting AI conversation
    if not lead.qualification:
        raise HTTPException(
            status_code=400,
            detail="Please complete the qualification form before starting the AI conversation."
        )

    # Generate initial greeting (not a full AI call — static template)
    greeting = generate_initial_greeting(lead)

    greeting_msg = Conversation(
        lead_id=lead_id,
        role="assistant",
        content=greeting,
        detected_intent="Exploring",
        recommended_course=None,
        should_escalate=0,
        escalation_reason=None,
    )
    db.add(greeting_msg)
    db.commit()
    db.refresh(greeting_msg)

    return {
        "message": "Conversation started",
        "greeting": greeting,
        "lead_name": lead.full_name,
    }


@router.post("/{lead_id}/chat")
def send_message(
    lead_id: int,
    payload: ChatMessageRequest,
    db: Session = Depends(get_db),
):
    """
    Stage 6: Main AI counselor chat endpoint.
    
    Flow:
    1. Validate lead and qualification exist
    2. Save user's message to DB
    3. Call Gemini AI with full conversation history (persistent memory)
    4. Parse AI response (message + intent + course recommendation)
    5. Check if intent triggers escalation (deterministic, not AI)
    6. Save AI response to DB
    7. Return AI message with metadata
    """
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead {lead_id} not found")

    if not lead.qualification:
        raise HTTPException(
            status_code=400,
            detail="Complete the qualification form before starting the AI conversation."
        )

    if not payload.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    # Save user message to DB
    user_msg = Conversation(
        lead_id=lead_id,
        role="user",
        content=payload.message.strip(),
    )
    db.add(user_msg)
    db.commit()

    # ── Call Gemini AI ─────────────────────────────────────────────────────────
    try:
        ai_message, intent, recommended_course, ai_should_escalate, escalation_reason = (
            get_ai_counselor_response(lead, payload.message.strip(), db)
        )
    except Exception as e:
        logger.error(f"AI service error for lead {lead_id}: {e}")
        # Graceful degradation — don't crash the conversation
        ai_message = (
            "I apologize, I'm experiencing a brief technical issue. "
            "Could you please try sending your message again? "
            "I'm here to help! 😊"
        )
        intent = "Exploring"
        recommended_course = None
        ai_should_escalate = False
        escalation_reason = None

    # ── Escalation Logic (Deterministic) ──────────────────────────────────────
    # Escalation is triggered by AI-detected intent, but the decision is deterministic
    escalation_created = False
    if ai_should_escalate or should_escalate(intent):
        reason = escalation_reason or f"Student shows {intent} intent and requires immediate attention."
        create_escalation(lead_id, reason, intent, db)
        escalation_created = True

    # Save AI response to DB
    ai_msg = Conversation(
        lead_id=lead_id,
        role="assistant",
        content=ai_message,
        detected_intent=intent,
        recommended_course=recommended_course,
        should_escalate=1 if (ai_should_escalate or should_escalate(intent)) else 0,
        escalation_reason=escalation_reason,
    )
    db.add(ai_msg)
    db.commit()
    db.refresh(ai_msg)

    return {
        "id": ai_msg.id,
        "message": ai_message,
        "intent": intent,
        "recommended_course": recommended_course,
        "should_escalate": ai_should_escalate or should_escalate(intent),
        "escalation_reason": escalation_reason,
        "escalation_created": escalation_created,
        "created_at": ai_msg.created_at.isoformat(),
    }


@router.get("/{lead_id}/conversation")
def get_conversation(lead_id: int, db: Session = Depends(get_db)):
    """
    Get the full conversation history for a lead.
    Returns all messages in chronological order.
    """
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail=f"Lead {lead_id} not found")

    messages = (
        db.query(Conversation)
        .filter(Conversation.lead_id == lead_id)
        .order_by(Conversation.created_at)
        .all()
    )

    # Find the last detected intent
    last_intent = None
    for msg in reversed(messages):
        if msg.role == "assistant" and msg.detected_intent:
            last_intent = msg.detected_intent
            break

    return {
        "lead_id": lead_id,
        "lead_name": lead.full_name,
        "total_messages": len(messages),
        "last_intent": last_intent,
        "messages": [
            {
                "id": msg.id,
                "role": msg.role,
                "content": msg.content,
                "detected_intent": msg.detected_intent,
                "recommended_course": msg.recommended_course,
                "should_escalate": bool(msg.should_escalate),
                "escalation_reason": msg.escalation_reason,
                "created_at": msg.created_at.isoformat(),
            }
            for msg in messages
        ],
    }
