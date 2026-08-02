"""
followup_service.py — Template-based follow-up message generator (Stage 8).

⚠️ NO AI USED HERE — All messages are template-based.

Generates personalized follow-up messages based on lead classification (HOT/WARM/COLD).
Templates are pre-defined strings with name substitution.
"""

from sqlalchemy.orm import Session
from typing import Optional

from app.models.lead import Lead
from app.models.score import LeadScore
from app.models.followup import FollowUp


# ── Follow-up Message Templates ────────────────────────────────────────────────
TEMPLATES = {
    "HOT": """Hi {name},

It was truly wonderful speaking with you about your digital marketing journey! 🎯

Based on your profile and goals, we're confident that our program can be a game-changer for your career. You have exactly the drive and clarity that our most successful students have had.

Here's what your next step looks like:
✅ Book a FREE 1-on-1 counseling session with our senior advisor
✅ Get a personalized course roadmap for your career goals
✅ Explore special admission offers available this month

We'd love to welcome you to the DigitalUdaan family. Would you like to schedule your counseling session today?

📞 Call/WhatsApp us: +91-9876500000
🌐 Visit: www.digitaludaan.in

Warm regards,
Team DigitalUdaan""",

    "WARM": """Hi {name},

Thank you for taking the time to speak with us about your digital marketing aspirations! 😊

We understand you're still exploring your options, and that's completely okay. We're here to help you make the most informed decision.

Here's how we can help you further:
📚 Download our free Course Comparison Guide
💬 Join our upcoming free webinar on Digital Marketing Careers
🗓️ Schedule a no-obligation counseling call at your convenience

Feel free to reach out anytime with questions — big or small. We're genuinely rooting for your success!

📞 Call/WhatsApp us: +91-9876500000
🌐 Visit: www.digitaludaan.in

Warm regards,
Team DigitalUdaan""",

    "COLD": """Hi {name},

Thank you for connecting with DigitalUdaan! 🙏

We completely understand that timing is everything, and you may not be ready to take the leap just yet. No pressure at all — great things take time, and we'll be here when you're ready.

Whenever you decide to begin your digital marketing journey, we'd be honored to be your learning partner.

In the meantime, feel free to:
📖 Follow our blog for free digital marketing tips
🎥 Watch our free YouTube tutorials
📧 Reply to this email with any questions

We believe in your potential and look forward to connecting when the time is right!

📞 Call/WhatsApp us: +91-9876500000
🌐 Visit: www.digitaludaan.in

With good wishes,
Team DigitalUdaan""",
}


def generate_followup(lead: Lead, classification: str, channel: str, db: Session) -> FollowUp:
    """
    Generate a personalized follow-up message based on lead classification.
    
    Uses the lead's first name for personalization.
    Template is selected based on HOT/WARM/COLD classification.
    No AI — purely deterministic template filling.

    Args:
        lead: The Lead ORM object
        classification: HOT, WARM, or COLD
        channel: email / whatsapp / sms
        db: Database session

    Returns:
        Persisted FollowUp ORM object
    """
    first_name = lead.full_name.split()[0]  # Extract first name
    template_key = classification if classification in TEMPLATES else "COLD"
    message = TEMPLATES[template_key].format(name=first_name)

    # Upsert: replace existing follow-up if present
    existing_followup = db.query(FollowUp).filter(FollowUp.lead_id == lead.id).first()
    if existing_followup:
        existing_followup.message = message
        existing_followup.template_used = template_key
        existing_followup.channel = channel
        existing_followup.status = "pending"
        db.commit()
        db.refresh(existing_followup)
        return existing_followup

    followup = FollowUp(
        lead_id=lead.id,
        message=message,
        template_used=template_key,
        channel=channel,
        status="pending",
    )
    db.add(followup)
    db.commit()
    db.refresh(followup)
    return followup


def get_followup_for_lead(lead_id: int, db: Session) -> Optional[FollowUp]:
    """Retrieve an existing follow-up for a lead."""
    return db.query(FollowUp).filter(FollowUp.lead_id == lead_id).first()
