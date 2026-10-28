"""Definitions for Choice, Noul, and Score decision questions."""

from pydantic import BaseModel, Field
from typing import List, Optional

class MaintenanceChoiceQuestion(BaseModel):
    """Choice question model for selecting maintenance triage action."""
    question_id: str = "q_triage_action"
    prompt: str = "Select the optimal maintenance response based on predicted RUL and FMEA diagnostics."
    options: List[str] = [
        "IMMEDIATE_MAINTENANCE_REQUIRED",
        "SCHEDULE_INSPECTION",
        "CONTINUE_MONITORING"
    ]

class RiskScoreQuestion(BaseModel):
    """Score question model for rating engine operational risk."""
    question_id: str = "q_risk_score"
    prompt: str = "Rate operational risk score from 0.0 (Safe) to 1.0 (Critical Catastrophic Failure)."
    min_score: float = 0.0
    max_score: float = 1.0
