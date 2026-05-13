"""
Agent Step 1: Risk Detection
Analyzes CRM data and calculates the "Ghosting Probability" (Relationship Entropy Score).

Physics Metaphor — Drag Coefficient:
  Calculates how much resistance the lead is putting up against the sales "stroke."
"""

import json
from backend.config import get_gemini_client, GEMINI_MODEL, GEMINI_TEMPERATURE
from backend.models import LeadData, RiskAnalysis


def safe_json_loads(raw_text: str) -> dict:
    """
    Robustly parse JSON from Gemini responses.
    Handles: markdown fences, literal newlines, unescaped control chars.
    """
    text = raw_text.strip()
    # Remove markdown code fences
    if text.startswith("```"):
        text = text.split("\n", 1)[-1]
    if text.endswith("```"):
        text = text[:-3].strip()
    if text.startswith("json"):
        text = text[4:].strip()

    # First attempt: direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Second attempt: fix literal newlines
    cleaned = text.replace('\\n', '<<NL>>')
    cleaned = cleaned.replace('\n', ' ')
    cleaned = cleaned.replace('\r', ' ')
    cleaned = cleaned.replace('\t', ' ')
    cleaned = cleaned.replace('<<NL>>', '\\n')
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Third attempt: extract JSON object from the text
    import re
    match = re.search(r'\{.*\}', cleaned, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    # Log the raw text for debugging and raise
    print(f"\n{'='*60}")
    print(f"DEBUG: Failed to parse Gemini response as JSON")
    print(f"DEBUG: Raw text ({len(raw_text)} chars):")
    print(repr(raw_text[:500]))
    print(f"{'='*60}\n")
    raise json.JSONDecodeError(
        f"Could not parse Gemini response", cleaned, 0
    )


RISK_DETECTION_PROMPT = """Act as a Lead Scientist specializing in B2B sales analytics. You work for IFP Petro, an oil recycling firm that provides recycled base oils to industrial clients.

I am providing you with CRM data for a lead. Your task is to calculate a 'Relationship Entropy Score' (Ghosting Probability).

## Lead Data
- **Name**: {name}
- **Company**: {company}
- **Role**: {role}
- **Industry**: {industry}
- **Days Since Last Contact**: {days_since_last_contact}
- **Total Interactions**: {total_interactions}
- **Last Interaction Type**: {last_interaction_type}
- **Response Length Trend** (word counts, oldest→newest): {response_length_trend}
- **Topics Discussed**: {topics_discussed}
- **Last Topic**: {last_topic}
- **Friction Points**: {friction_points}
- **CRM Notes**: {crm_notes}
- **Estimated Deal Value**: ₹{estimated_deal_value} Lakhs

## Analysis Framework

### 1. Temporal Decay
How does the `days_since_last_contact` ({days_since_last_contact} days) compare to the standard 4-day B2B sales cycle?
- 0-4 days = Normal cadence
- 5-8 days = Mild decay (1.25x-2x cycle)
- 9-14 days = Significant decay (2.25x-3.5x cycle)
- 15+ days = Critical decay (>3.75x cycle)

### 2. Signal Viscosity
Is the response_length getting shorter? Analyze the trend: {response_length_trend}
- Stable/increasing = Healthy engagement
- Gradual decline = Interest waning
- Sharp drop to 0 = Communication ceased
- Single response then silence = Never truly engaged

### 3. Friction Points
Did the lead ask about critical topics and then stop responding?
- Pricing concerns followed by silence = Price shock
- Regulatory compliance followed by silence = Fear of non-compliance
- Technical specs followed by silence = Quality doubts
- Check if any of these friction points are present: {friction_points}

## Output Format (respond in valid JSON only, no markdown code fences):
{{
    "risk_score": <0-100 integer>,
    "ghosting_signals": ["signal 1", "signal 2", ...],
    "entropy_level": "<Low|Medium|High>",
    "temporal_decay_note": "<your analysis of contact timing, keep on ONE line>",
    "signal_viscosity_note": "<your analysis of response length trends, keep on ONE line>",
    "friction_analysis": "<analysis of friction points, keep on ONE line, or null if no friction>"
}}

CRITICAL: Respond ONLY with valid JSON. No explanations, no markdown, no code fences. Keep ALL string values on a SINGLE LINE — do not use newlines inside JSON strings."""


async def detect_risk(lead: LeadData) -> RiskAnalysis:
    """
    Run the Risk Detection agent on a single lead.
    Returns a RiskAnalysis with ghosting probability score and signals.
    """
    client = get_gemini_client()

    prompt = RISK_DETECTION_PROMPT.format(
        name=lead.name,
        company=lead.company,
        role=lead.role,
        industry=lead.industry,
        days_since_last_contact=lead.days_since_last_contact,
        total_interactions=lead.total_interactions,
        last_interaction_type=lead.last_interaction_type,
        response_length_trend=" → ".join(map(str, lead.response_length_trend)) if lead.response_length_trend else "No data",
        topics_discussed=", ".join(lead.topics_discussed) if lead.topics_discussed else "None recorded",
        last_topic=lead.last_topic or "None",
        friction_points=", ".join(lead.friction_points) if lead.friction_points else "None identified",
        crm_notes=lead.crm_notes or "No notes available",
        estimated_deal_value=lead.estimated_deal_value or 0,
    )

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config={
            "temperature": GEMINI_TEMPERATURE,
            "response_mime_type": "application/json",
            "response_schema": RiskAnalysis,
        },
    )

    result = safe_json_loads(response.text)
    return RiskAnalysis(**result)

