"""
ai_service.py — Google Gemini AI integration for the AI counselor (Stage 6).
Uses the new google-genai SDK (google.genai).

✅ AI IS USED HERE — This is the ONLY module that calls Gemini AI.

Responsibilities:
1. Build student-aware system prompts with full context
2. Inject course knowledge base into the prompt
3. Maintain conversation memory via message history
4. Parse structured JSON responses from Gemini
5. Detect user intent (Purchase Ready, Fee Negotiation, etc.)
6. Trigger escalation signals via response metadata
"""

import json
import re
import logging
from pathlib import Path
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session

from google import genai
from google.genai import types

from app.core.config import settings
from app.models.lead import Lead
from app.models.qualification import Qualification
from app.models.score import LeadScore
from app.models.conversation import Conversation

logger = logging.getLogger(__name__)

# ── Load Course Knowledge Base (once at module level) ──────────────────────────
_COURSES_PATH = Path(__file__).parent.parent / "data" / "courses.json"
with open(_COURSES_PATH, "r", encoding="utf-8") as f:
    COURSES = json.load(f)

# ── Valid Intent Values ─────────────────────────────────────────────────────────
VALID_INTENTS = {
    "Exploring",
    "Interested",
    "Fee Negotiation",
    "Purchase Ready",
    "Human Assistance Needed",
}

ESCALATION_INTENTS = {"Purchase Ready", "Fee Negotiation", "Human Assistance Needed"}


def _get_client() -> genai.Client:
    """Return a configured Gemini client."""
    return genai.Client(api_key=settings.gemini_api_key)


def _build_courses_context() -> str:
    """Format courses JSON into readable text for the system prompt."""
    lines = []
    for course in COURSES:
        lines.append(f"""
Course: {course['name']}
   - Duration: {course['duration_months']} months
   - Fees: Rs.{course['fees_inr']:,}
   - EMI: {'Yes - ' + course['emi_options'] if course['emi_available'] else 'Not available'}
   - Placement: {'Yes - ' + course['placement_details'] if course['placement_support'] else course['placement_details']}
   - Daily Time Required: ~{course['time_commitment_hours_per_day']} hours/day
   - Ideal For: {', '.join(course['ideal_for'])}
   - Career Outcomes: {', '.join(course['career_outcomes'])}
   - Description: {course['description']}
   - Key Modules: {', '.join(course['modules'][:5])} and more
""")
    return "\n".join(lines)


def _build_student_profile(
    lead: Lead,
    qualification: Optional[Qualification],
    score: Optional[LeadScore],
) -> str:
    """Build a student profile section for the system prompt."""
    profile_lines = [
        f"Student Name: {lead.full_name}",
        f"Contact: {lead.email} | {lead.mobile_number}",
        f"Lead Source: {lead.lead_source}",
    ]

    if qualification:
        profile_lines += [
            f"Profession: {qualification.profession}",
            f"Primary Goal: {qualification.primary_goal}",
            f"Start Timeline: {qualification.start_timeline}",
            f"Main Concern: {qualification.main_concern}",
            f"Seriousness Level: {qualification.seriousness_level}",
        ]

    if score:
        profile_lines += [
            f"Lead Score: {score.total_score}/130",
            f"Lead Classification: {score.classification} LEAD",
        ]

    return "\n".join(profile_lines)


def _build_system_prompt(
    lead: Lead,
    qualification: Optional[Qualification],
    score: Optional[LeadScore],
) -> str:
    """
    Construct the full system prompt for Gemini.
    Includes role, institute info, course knowledge base, student profile, and JSON format.
    """
    student_profile = _build_student_profile(lead, qualification, score)
    courses_context = _build_courses_context()

    return f"""You are Aisha, a warm, professional, and highly empathetic admission counselor at DigitalUdaan - a leading Digital Marketing Institute in India.

Your personality:
- Friendly, conversational, and genuinely caring
- You speak like a real human counselor, not a bot
- You use the student's first name occasionally to keep it personal
- You're encouraging, honest, and solutions-oriented
- You handle objections gracefully without being pushy

Your primary goals:
1. Understand the student's situation and career goals deeply
2. Answer their questions about digital marketing and our courses
3. Recommend the BEST course for them based on their profile, goals, budget, and time
4. Handle objections naturally (fees, time, job prospects, etc.)
5. Build trust and guide them toward a confident enrollment decision

=== INSTITUTE INFORMATION ===
Institute: DigitalUdaan
Tagline: "Your Digital Career Starts Here"
Available online, serving students across India
Contact: +91-9876500000 | www.digitaludaan.in
Highlights:
- 5+ years of training excellence
- 10,000+ alumni placed
- Industry-certified curriculum
- Live sessions with working professionals

=== OUR COURSES ===
{courses_context}

=== STUDENT PROFILE ===
{student_profile}

=== CONVERSATION INSTRUCTIONS ===
- Use the student's profile to personalize every response
- If the student mentions time constraints, remember this throughout the conversation
- If they mention budget concerns, acknowledge it empathetically and discuss EMI options
- Recommend the most suitable course based on their goals, timeline, and budget
- When you recommend a course, clearly explain WHY it suits this specific student
- Keep responses focused and conversational - not too long, not too short

=== CRITICAL: RESPONSE FORMAT ===
You MUST respond with valid JSON in exactly this format - no extra text outside the JSON:

{{
  "message": "Your natural, conversational counselor response here",
  "intent": "One of: Exploring | Interested | Fee Negotiation | Purchase Ready | Human Assistance Needed",
  "recommended_course": "Course name if recommending one, or null",
  "should_escalate": true or false,
  "escalation_reason": "Why human counselor needed, or null"
}}

Intent Classification Guide:
- Exploring: Just curious, no clear interest yet
- Interested: Shows genuine interest, asking specific questions
- Fee Negotiation: Asking about discounts, EMI, scholarships, or payment plans
- Purchase Ready: Ready to join, asking about enrollment process or joining dates
- Human Assistance Needed: Explicitly asks to speak to a person

Set should_escalate to true ONLY for: Purchase Ready, Fee Negotiation, or Human Assistance Needed."""


def _parse_ai_response(raw_response: str) -> dict:
    """
    Parse the structured JSON response from Gemini.
    Handles markdown code blocks and falls back gracefully if parsing fails.
    """
    cleaned = raw_response.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        parsed = json.loads(cleaned)
        intent = parsed.get("intent", "Exploring")
        if intent not in VALID_INTENTS:
            intent = "Exploring"

        return {
            "message": str(parsed.get("message", "I'm here to help! Could you tell me more about your goals?")),
            "intent": intent,
            "recommended_course": parsed.get("recommended_course"),
            "should_escalate": bool(parsed.get("should_escalate", False)),
            "escalation_reason": parsed.get("escalation_reason"),
        }

    except (json.JSONDecodeError, KeyError) as e:
        logger.warning(f"Failed to parse AI response as JSON: {e}")
        return {
            "message": raw_response[:2000] if len(raw_response) > 2000 else raw_response,
            "intent": "Exploring",
            "recommended_course": None,
            "should_escalate": False,
            "escalation_reason": None,
        }


def _format_history_for_gemini(conversations: List[Conversation]) -> List[types.Content]:
    """
    Convert stored conversation records to Gemini's Content format.
    Gemini uses 'user' and 'model' roles.
    """
    history = []
    for msg in conversations:
        role = "model" if msg.role == "assistant" else "user"
        history.append(
            types.Content(role=role, parts=[types.Part(text=msg.content)])
        )
    return history


def get_ai_counselor_response(
    lead: Lead,
    user_message: str,
    db: Session,
) -> Tuple[str, str, Optional[str], bool, Optional[str]]:
    """
    Main AI counselor function. Sends user message to Gemini with full context.

    Process:
    1. Load lead qualification and score from DB
    2. Build personalized system prompt
    3. Load full conversation history (enables persistent memory)
    4. Send to Gemini using google.genai SDK
    5. Parse structured JSON response
    6. Return parsed values for storage and escalation decisions

    Returns:
        Tuple of (ai_message, intent, recommended_course, should_escalate, escalation_reason)
    """
    client = _get_client()

    # Load related data
    qualification = db.query(Qualification).filter(Qualification.lead_id == lead.id).first()
    score = db.query(LeadScore).filter(LeadScore.lead_id == lead.id).first()

    # Build system prompt with full student context
    system_prompt = _build_system_prompt(lead, qualification, score)

    # Load existing conversation history (this is the persistent memory)
    existing_conversations = (
        db.query(Conversation)
        .filter(Conversation.lead_id == lead.id)
        .order_by(Conversation.created_at)
        .all()
    )

    # Format history for Gemini
    history = _format_history_for_gemini(existing_conversations)

    # Build the full contents list: history + new user message
    contents = history + [
        types.Content(role="user", parts=[types.Part(text=user_message)])
    ]

    # Call Gemini API with the new SDK
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.7,
            top_p=0.9,
            max_output_tokens=1024,
        ),
    )

    raw_text = response.text

    # Parse the structured response
    parsed = _parse_ai_response(raw_text)

    return (
        parsed["message"],
        parsed["intent"],
        parsed["recommended_course"],
        parsed["should_escalate"],
        parsed["escalation_reason"],
    )


def generate_initial_greeting(lead: Lead) -> str:
    """
    Generate the first message from the AI counselor when conversation starts.
    Simple template — not a Gemini call.
    """
    first_name = lead.full_name.split()[0]
    return (
        f"Hello {first_name}! I'm Aisha, your personal admission counselor at DigitalUdaan.\n\n"
        f"I saw that you showed interest in our Digital Marketing Programs, and I'd love to help you find the perfect course for your goals!\n\n"
        f"Before I recommend anything, I'd love to understand your situation better. "
        f"Could you start by telling me a bit about yourself - what you currently do and what you're hoping to achieve with digital marketing?"
    )
