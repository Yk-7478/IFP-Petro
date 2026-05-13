"""
Pipeline Orchestrator for IFP Petro Lead Ghost Detection system.
Runs the 3-step Linear Agentic Workflow: Risk Detection → Strategy → Outreach.

This is the core engine that chains the three agents sequentially,
where each step's output feeds into the next step's context.
"""

import traceback
import asyncio
from backend.models import LeadData, PipelineResult, RiskAnalysis, RecoveryStrategy, OutreachContent
from backend.agents.risk_detector import detect_risk
from backend.agents.strategy_engine import determine_strategy
from backend.agents.outreach_writer import generate_outreach


async def run_pipeline(lead: LeadData) -> PipelineResult:
    """
    Execute the full 3-step agentic pipeline for a single lead.

    Flow:
        Step 1 (Risk Detection) → RiskAnalysis
            ↓
        Step 2 (Strategic Recovery) → RecoveryStrategy
            ↓
        Step 3 (Personalized Outreach) → OutreachContent
            ↓
        Combined → PipelineResult
    """

    # ─── Step 1: Risk Detection ────────────────────────────────────────────
    # "Drag Coefficient" — How much resistance is the lead putting up?
    print(f"  [Step 1/3] Detecting risk for {lead.name} ({lead.company})...")
    risk_analysis: RiskAnalysis = await detect_risk(lead)
    print(f"  [Step 1/3] ✓ Risk Score: {risk_analysis.risk_score}% | Entropy: {risk_analysis.entropy_level.value}")

    # ─── Step 2: Strategic Recovery ────────────────────────────────────────
    # "Pivot Turn" — Change direction to maintain momentum
    print(f"  [Step 2/3] Determining recovery strategy...")
    recovery_strategy: RecoveryStrategy = await determine_strategy(lead, risk_analysis)
    print(f"  [Step 2/3] ✓ Manoeuvre: {recovery_strategy.manoeuvre.value} | Urgency: {recovery_strategy.urgency}")

    # ─── Step 3: Personalized Outreach ─────────────────────────────────────
    # "Surface Tension" — Break the ice without scaring the fish
    print(f"  [Step 3/3] Generating personalized outreach...")
    outreach_content: OutreachContent = await generate_outreach(
        lead, risk_analysis, recovery_strategy
    )
    print(f"  [Step 3/3] ✓ LinkedIn + Email messages generated")

    # ─── Combine Results ───────────────────────────────────────────────────
    return PipelineResult(
        lead_id=lead.lead_id,
        lead_name=lead.name,
        company=lead.company,
        risk_analysis=risk_analysis,
        recovery_strategy=recovery_strategy,
        outreach_content=outreach_content,
    )


async def run_batch_pipeline(leads: list[LeadData]) -> tuple[list[PipelineResult], list[dict]]:
    """
    Run the pipeline for multiple leads sequentially.
    Returns a tuple of (successful results, errors).
    """
    results: list[PipelineResult] = []
    errors: list[dict] = []

    for i, lead in enumerate(leads):
        print(f"\n{'='*60}")
        print(f"Processing lead {i+1}/{len(leads)}: {lead.name} ({lead.company})")
        print(f"{'='*60}")

        try:
            result = await run_pipeline(lead)
            results.append(result)
            print(f"✓ Pipeline complete for {lead.name}")
        except Exception as e:
            error_info = {
                "lead_id": lead.lead_id,
                "lead_name": lead.name,
                "error": str(e),
                "traceback": traceback.format_exc(),
            }
            errors.append(error_info)
            print(f"✗ Pipeline failed for {lead.name}: {e}")

        # Rate limit protection: Gemini free tier allows 15 requests per minute.
        # Each lead takes 3 requests. We wait 12 seconds between leads to ensure
        # we never exceed 15 requests per minute.
        if i < len(leads) - 1:
            print(f"⏳ Waiting 12 seconds to respect Gemini API rate limits...")
            await asyncio.sleep(12)

    print(f"\n{'='*60}")
    print(f"Batch complete: {len(results)} succeeded, {len(errors)} failed")
    print(f"{'='*60}")

    return results, errors
