"""
Agent Step 2: Strategic Recovery
Based on the risk score, decides the "Next Best Action" (Recovery Manoeuvre).

Physics Metaphor — The Pivot Turn:
  Knowing when to change direction to maintain momentum without losing the lead.
"""

from backend.config import get_gemini_client, GEMINI_MODEL, GEMINI_TEMPERATURE
from backend.models import LeadData, RiskAnalysis, RecoveryStrategy
from backend.agents.risk_detector import safe_json_loads


STRATEGY_PROMPT = """Act as a Senior B2B Sales Strategist for IFP Petro, an oil recycling company that provides recycled base oils.

## Context
IFP Petro provides recycled base oils (Group I & II) to industrial clients in India. A 'Hard Sell' approach can scare away technical leads (like Plant Engineers or R&D Managers) who need to build confidence in recycled oil quality.

## Lead Profile
- **Name**: {name}
- **Company**: {company}
- **Role**: {role}
- **Industry**: {industry}
- **Estimated Deal Value**: ₹{estimated_deal_value} Lakhs
- **Total Interactions**: {total_interactions}
- **Topics of Interest**: {topics_discussed}
- **Last Topic**: {last_topic}
- **Friction Points**: {friction_points}
- **CRM Notes**: {crm_notes}

## Risk Assessment (from previous analysis)
- **Risk Score**: {risk_score}%
- **Entropy Level**: {entropy_level}
- **Ghosting Signals**: {ghosting_signals}
- **Temporal Decay**: {temporal_decay_note}
- **Signal Viscosity**: {signal_viscosity_note}
- **Friction Analysis**: {friction_analysis}

## Your Task
Choose ONE of the following 'Recovery Manoeuvres' and justify your choice:

### Option 1: "The Value-Add"
Send a technical whitepaper or resource relevant to their interest area. Examples:
- Whitepaper on "Viscosity Retention in Recycled Base Oils"
- Case study on successful recycled oil integration
- Third-party lab test results / compliance certificates
Best for: Technical leads who went silent after quality/spec concerns

### Option 2: "The Soft Check-in"
A low-pressure message acknowledging their busy schedule. No sales pitch.
Best for: Leads who were engaged but may be dealing with internal processes (budget approval, restructuring)

### Option 3: "The Executive Escalation"
Have a senior manager reach out with a special offer or strategic partnership proposal.
Best for: High-value leads where a senior-to-senior conversation could unblock the deal

## Decision Factors to Consider
1. The lead's role (technical vs. commercial vs. executive)
2. The deal value vs. the effort required
3. The specific friction points and whether they can be addressed
4. The stage of the relationship (early vs. deep engagement)

## Output Format (respond in valid JSON only, no markdown code fences):
{{
    "manoeuvre": "<The Value-Add|The Soft Check-in|The Executive Escalation>",
    "justification": "<detailed justification based on the lead's specific behavior, 3-4 sentences>",
    "ltv_assessment": "<lifetime value assessment: what's at stake if we lose this lead, 2-3 sentences>",
    "urgency": "<Low|Medium|High>"
}}

CRITICAL: Respond ONLY with valid JSON. No explanations, no markdown, no code fences. Keep ALL string values on a SINGLE LINE — do not use newlines inside JSON strings."""


async def determine_strategy(lead: LeadData, risk: RiskAnalysis) -> RecoveryStrategy:
    """
    Run the Strategic Recovery agent.
    Takes lead data and risk analysis, returns the recommended recovery manoeuvre.
    """
    client = get_gemini_client()

    prompt = STRATEGY_PROMPT.format(
        name=lead.name,
        company=lead.company,
        role=lead.role,
        industry=lead.industry,
        estimated_deal_value=lead.estimated_deal_value or 0,
        total_interactions=lead.total_interactions,
        topics_discussed=", ".join(lead.topics_discussed) if lead.topics_discussed else "None recorded",
        last_topic=lead.last_topic or "None",
        friction_points=", ".join(lead.friction_points) if lead.friction_points else "None identified",
        crm_notes=lead.crm_notes or "No notes available",
        risk_score=risk.risk_score,
        entropy_level=risk.entropy_level.value,
        ghosting_signals="\n  - ".join(risk.ghosting_signals) if risk.ghosting_signals else "None",
        temporal_decay_note=risk.temporal_decay_note,
        signal_viscosity_note=risk.signal_viscosity_note,
        friction_analysis=risk.friction_analysis or "No friction points identified",
    )

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config={
            "temperature": GEMINI_TEMPERATURE,
            "response_mime_type": "application/json",
            "response_schema": RecoveryStrategy,
        },
    )

    result = safe_json_loads(response.text)
    return RecoveryStrategy(**result)
