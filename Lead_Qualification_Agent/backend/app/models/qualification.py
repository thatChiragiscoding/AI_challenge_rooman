"""
qualification.py — SQLAlchemy ORM model for MCQ qualification form responses.

Stores the 5 MCQ answers submitted by the student in Stage 3.
One-to-one relationship with Lead.
"""

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class Qualification(Base):
    __tablename__ = "qualifications"

    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), unique=True, nullable=False)

    # ── MCQ Answers ────────────────────────────────────────────────────────────
    profession = Column(String(50), nullable=False)       # Q1: Student / Working Professional / Freelancer / Business Owner
    primary_goal = Column(String(50), nullable=False)     # Q2: Get a Job / Career Switch / Start Freelancing / Grow Business
    start_timeline = Column(String(50), nullable=False)   # Q3: Immediately / Within 1 Month / Within 3 Months / Just Exploring
    main_concern = Column(String(50), nullable=False)     # Q4: Course Fees / Time Availability / Job Opportunities / Need More Information
    seriousness_level = Column(String(50), nullable=False) # Q5: Ready To Join / Need Counseling / Comparing Institutes / Just Browsing

    submitted_at = Column(DateTime, default=datetime.utcnow)

    # ── Relationship ───────────────────────────────────────────────────────────
    lead = relationship("Lead", back_populates="qualification")

    def __repr__(self) -> str:
        return f"<Qualification(lead_id={self.lead_id}, profession='{self.profession}')>"
