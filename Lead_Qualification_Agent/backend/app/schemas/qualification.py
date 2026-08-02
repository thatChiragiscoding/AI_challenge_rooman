"""
qualification.py (schemas) — Pydantic v2 schemas for MCQ form submission and response.
Uses Pydantic v2 field_validator syntax.
"""

from pydantic import BaseModel, field_validator
from datetime import datetime


# Valid option sets for each question
PROFESSION_OPTIONS = ["Student", "Working Professional", "Freelancer", "Business Owner"]
GOAL_OPTIONS = ["Get a Job", "Career Switch", "Start Freelancing", "Grow Business"]
TIMELINE_OPTIONS = ["Immediately", "Within 1 Month", "Within 3 Months", "Just Exploring"]
CONCERN_OPTIONS = ["Course Fees", "Time Availability", "Job Opportunities", "Need More Information"]
SERIOUSNESS_OPTIONS = ["Ready To Join", "Need Counseling", "Comparing Institutes", "Just Browsing"]


class QualificationSubmit(BaseModel):
    """Request body for submitting qualification form answers."""
    profession: str
    primary_goal: str
    start_timeline: str
    main_concern: str
    seriousness_level: str

    @field_validator("profession")
    @classmethod
    def validate_profession(cls, v):
        if v not in PROFESSION_OPTIONS:
            raise ValueError(f"profession must be one of: {PROFESSION_OPTIONS}")
        return v

    @field_validator("primary_goal")
    @classmethod
    def validate_primary_goal(cls, v):
        if v not in GOAL_OPTIONS:
            raise ValueError(f"primary_goal must be one of: {GOAL_OPTIONS}")
        return v

    @field_validator("start_timeline")
    @classmethod
    def validate_start_timeline(cls, v):
        if v not in TIMELINE_OPTIONS:
            raise ValueError(f"start_timeline must be one of: {TIMELINE_OPTIONS}")
        return v

    @field_validator("main_concern")
    @classmethod
    def validate_main_concern(cls, v):
        if v not in CONCERN_OPTIONS:
            raise ValueError(f"main_concern must be one of: {CONCERN_OPTIONS}")
        return v

    @field_validator("seriousness_level")
    @classmethod
    def validate_seriousness_level(cls, v):
        if v not in SERIOUSNESS_OPTIONS:
            raise ValueError(f"seriousness_level must be one of: {SERIOUSNESS_OPTIONS}")
        return v


class QualificationResponse(BaseModel):
    """Response schema for stored qualification data."""
    id: int
    lead_id: int
    profession: str
    primary_goal: str
    start_timeline: str
    main_concern: str
    seriousness_level: str
    submitted_at: datetime

    model_config = {"from_attributes": True}
