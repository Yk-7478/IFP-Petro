"""
Pydantic models for the IFP Petro Lead Ghost Detection system.
Defines schemas for leads, risk analysis, recovery strategy, and outreach content.
"""

from __future__ import annotations
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


# ─── Enums ─────────────────────────────────────────────────────────────────────

class EntropyLevel(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class RecoveryManoeuvre(str, Enum):
    VALUE_ADD = "The Value-Add"
    SOFT_CHECKIN = "The Soft Check-in"
    EXECUTIVE_ESCALATION = "The Executive Escalation"


class InteractionType(str, Enum):
    EMAIL = "Email"
    CALL = "Call"
    LINKEDIN = "LinkedIn"
    MEETING = "Meeting"
    WHATSAPP = "WhatsApp"


# ─── Lead Data (Input) ────────────────────────────────────────────────────────

class LeadData(BaseModel):
    """Raw CRM data for a single lead."""
    lead_id: str = Field(..., description="Unique identifier for the lead")
    name: str = Field(..., description="Full name of the lead")
    company: str = Field(..., description="Company name")
    role: str = Field(..., description="Job title / role")
    industry: str = Field(default="Oil & Gas", description="Industry vertical")
    email: Optional[str] = Field(default=None, description="Email address")
    linkedin_url: Optional[str] = Field(default=None, description="LinkedIn profile URL")
    days_since_last_contact: int = Field(..., description="Days since last contact")
    total_interactions: int = Field(..., description="Total number of interactions")
    last_interaction_type: str = Field(..., description="Type of last interaction")
    response_length_trend: list[int] = Field(
        default_factory=list,
        description="Word count of last N responses (newest last)"
    )
    topics_discussed: list[str] = Field(
        default_factory=list,
        description="List of topics discussed in conversations"
    )
    last_topic: Optional[str] = Field(default=None, description="Most recent topic discussed")
    friction_points: list[str] = Field(
        default_factory=list,
        description="Points where the lead showed resistance or concern"
    )
    crm_notes: Optional[str] = Field(
        default=None,
        description="Free-text notes from the sales rep"
    )
    estimated_deal_value: Optional[float] = Field(
        default=None,
        description="Estimated deal value in INR lakhs"
    )


# ─── Step 1: Risk Detection Output ────────────────────────────────────────────

class RiskAnalysis(BaseModel):
    """Output from the Risk Detection agent."""
    risk_score: int = Field(
        ..., ge=0, le=100,
        description="Ghosting probability score (0-100%)"
    )
    ghosting_signals: list[str] = Field(
        default_factory=list,
        description="Primary ghosting signals identified"
    )
    entropy_level: EntropyLevel = Field(
        ..., description="Overall entropy level"
    )
    temporal_decay_note: str = Field(
        ..., description="Analysis of contact timing vs B2B cycle"
    )
    signal_viscosity_note: str = Field(
        ..., description="Analysis of response length trends"
    )
    friction_analysis: Optional[str] = Field(
        default=None,
        description="Analysis of friction points and their impact"
    )


# ─── Step 2: Strategic Recovery Output ─────────────────────────────────────────

class RecoveryStrategy(BaseModel):
    """Output from the Strategic Recovery agent."""
    manoeuvre: RecoveryManoeuvre = Field(
        ..., description="Chosen recovery manoeuvre"
    )
    justification: str = Field(
        ..., description="Detailed justification for the chosen strategy"
    )
    ltv_assessment: str = Field(
        ..., description="Lifetime value assessment of the lead"
    )
    urgency: str = Field(
        default="Medium",
        description="Urgency level for action (Low/Medium/High)"
    )


# ─── Step 3: Personalized Outreach Output ──────────────────────────────────────

class OutreachContent(BaseModel):
    """Output from the Personalized Outreach agent."""
    linkedin_message: str = Field(
        ..., description="Personalized LinkedIn message"
    )
    email_subject: str = Field(
        ..., description="Email subject line"
    )
    email_body: str = Field(
        ..., description="Full email body text"
    )


# ─── Combined Pipeline Result ──────────────────────────────────────────────────

class PipelineResult(BaseModel):
    """Combined result from the full 3-step pipeline."""
    lead_id: str
    lead_name: str
    company: str
    risk_analysis: RiskAnalysis
    recovery_strategy: RecoveryStrategy
    outreach_content: OutreachContent


# ─── API Response Models ────────────────────────────────────────────────────────

class LeadListResponse(BaseModel):
    """Response for the leads list endpoint."""
    leads: list[LeadData]
    total: int


class AnalysisResponse(BaseModel):
    """Response for the analysis endpoint."""
    success: bool
    result: Optional[PipelineResult] = None
    error: Optional[str] = None


class BatchAnalysisResponse(BaseModel):
    """Response for the batch analysis endpoint."""
    success: bool
    results: list[PipelineResult] = Field(default_factory=list)
    errors: list[dict] = Field(default_factory=list)
    total_processed: int = 0
