"""
Agent Step 3: Personalized Outreach
Drafts the actual recovery messages (LinkedIn + Email).

Physics Metaphor — Surface Tension:
  Breaking the ice without making a big splash that scares the "fish."
"""

from backend.config import get_gemini_client, GEMINI_MODEL, GEMINI_TEMPERATURE
from backend.models import LeadData, RiskAnalysis, RecoveryStrategy, OutreachContent
from backend.agents.risk_detector import safe_json_loads


OUTREACH_PROMPT = """Draft personalized outreach messages for a lead at IFP Petro (an oil recycling company that provides recycled base oils).

## Lead Context
- **Name**: {name}
- **Company**: {company}
- **Role**: {role}
- **Last Topic Discussed**: {last_topic}
- **Topics of Interest**: {topics_discussed}
- **Friction Points**: {friction_points}
- **CRM Notes**: {crm_notes}
- **Days Since Last Contact**: {days_since_last_contact}

## Risk Assessment
- **Risk Score**: {risk_score}% ({entropy_level} Entropy)
- **Key Signals**: {ghosting_signals}

## Chosen Strategy: {manoeuvre}
**Justification**: {justification}

## Your Task
Create TWO messages:

### 1. LinkedIn Message
- Keep it under 300 characters (LinkedIn connection message limit) OR under 1900 characters (InMail)
- If the strategy is "The Soft Check-in," keep it very brief and casual
- If "The Value-Add," mention a specific resource you're sharing
- If "The Executive Escalation," this should come from a VP/Director

### 2. Email
- Professional subject line that doesn't look like spam
- Body: 3-4 short paragraphs maximum
- Reference a SPECIFIC detail from their last interaction (e.g., their concern about '{last_topic}')
- Make the tone professional, technical, but empathetic

## CRITICAL CONSTRAINTS
1. Do NOT sound like a bot or use generic sales phrases ("Hope this email finds you well", "Touching base", "Circling back")
2. Mention a SPECIFIC technical detail from their conversations: topics like {last_topic}, or specs like TBN, Flash Point, Pour Point, Viscosity Index
3. The Call-to-Action must be "Low Friction" — examples:
   ✅ "Can I send you a 1-page spec sheet?"
   ✅ "Would a 2-minute test report summary be useful?"
   ✅ "Happy to share our latest lab results if helpful"
   ❌ "Can we schedule an hour-long meeting?"
   ❌ "When can I present to your team?"
4. Sign off as the appropriate IFP Petro representative based on the strategy

## Output Format (respond in valid JSON only, no markdown code fences):
{{
    "linkedin_message": "<the LinkedIn message text>",
    "email_subject": "<email subject line>",
    "email_body": "<full email body text>"
}}

CRITICAL: Respond ONLY with valid JSON. No explanations, no markdown, no code fences. Keep ALL string values on a SINGLE LINE — do not use newlines inside JSON strings. Use \\n for line breaks within email body."""


async def generate_outreach(
    lead: LeadData,
    risk: RiskAnalysis,
    strategy: RecoveryStrategy,
) -> OutreachContent:
    """
    Run the Personalized Outreach agent.
    Takes full pipeline context and generates LinkedIn message + Email.
    """
    client = get_gemini_client()

    prompt = OUTREACH_PROMPT.format(
        name=lead.name,
        company=lead.company,
        role=lead.role,
        last_topic=lead.last_topic or "General inquiry",
        topics_discussed=", ".join(lead.topics_discussed) if lead.topics_discussed else "None recorded",
        friction_points=", ".join(lead.friction_points) if lead.friction_points else "None identified",
        crm_notes=lead.crm_notes or "No notes available",
        days_since_last_contact=lead.days_since_last_contact,
        risk_score=risk.risk_score,
        entropy_level=risk.entropy_level.value,
        ghosting_signals="; ".join(risk.ghosting_signals) if risk.ghosting_signals else "None",
        manoeuvre=strategy.manoeuvre.value,
        justification=strategy.justification,
    )

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
        config={
            "temperature": 0.8,  # Slightly higher for creative writing
            "response_mime_type": "application/json",
            "response_schema": OutreachContent,
        },
    )

    result = safe_json_loads(response.text)
    return OutreachContent(**result)
