"""
FastAPI application entry point for IFP Petro Lead Ghost Detection system.
Serves the API endpoints and the frontend static files.
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from backend.models import (
    LeadData,
    LeadListResponse,
    AnalysisResponse,
    BatchAnalysisResponse,
    PipelineResult,
)
from backend.services.data_ingestion import parse_csv_content, load_mock_data
from backend.services.pipeline import run_pipeline, run_batch_pipeline


# ─── In-Memory Lead Store ──────────────────────────────────────────────────────
leads_store: dict[str, LeadData] = {}
results_store: dict[str, PipelineResult] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load mock data on startup."""
    print("🛢️  IFP Petro — Lead Ghost Detection & Recovery Agent")
    print("   Loading mock CRM data...")
    try:
        mock_leads = load_mock_data()
        for lead in mock_leads:
            leads_store[lead.lead_id] = lead
        print(f"   ✓ Loaded {len(mock_leads)} leads from mock data")
    except Exception as e:
        print(f"   ⚠ Could not load mock data: {e}")
    yield
    print("   Shutting down...")


# ─── FastAPI App ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="IFP Petro — Lead Ghost Detection",
    description="AI-powered CRM intelligence for detecting ghosting leads and generating recovery outreach",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Determine Paths ──────────────────────────────────────────────────────────
# backend/main.py → project root is one level up
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(PROJECT_ROOT, "frontend")


# ─── API Endpoints ─────────────────────────────────────────────────────────────

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "IFP Petro Lead Ghost Detection"}


@app.get("/api/leads", response_model=LeadListResponse)
async def get_leads():
    """Get all loaded leads."""
    leads = list(leads_store.values())
    return LeadListResponse(leads=leads, total=len(leads))


@app.get("/api/leads/mock", response_model=LeadListResponse)
async def load_mock():
    """Load/reload mock CRM data."""
    leads_store.clear()
    results_store.clear()
    mock_leads = load_mock_data()
    for lead in mock_leads:
        leads_store[lead.lead_id] = lead
    return LeadListResponse(leads=mock_leads, total=len(mock_leads))


@app.post("/api/leads/upload", response_model=LeadListResponse)
async def upload_leads(file: UploadFile = File(...)):
    """Upload a CSV file with lead data."""
    if not file.filename or not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a CSV file")

    content = await file.read()
    try:
        new_leads = parse_csv_content(content)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse CSV: {str(e)}")

    # Replace the store
    leads_store.clear()
    results_store.clear()
    for lead in new_leads:
        leads_store[lead.lead_id] = lead

    return LeadListResponse(leads=new_leads, total=len(new_leads))


@app.post("/api/analyze/{lead_id}", response_model=AnalysisResponse)
async def analyze_lead(lead_id: str):
    """Run the full 3-step analysis pipeline for a single lead."""
    if lead_id not in leads_store:
        raise HTTPException(status_code=404, detail=f"Lead {lead_id} not found")

    lead = leads_store[lead_id]
    try:
        result = await run_pipeline(lead)
        results_store[lead_id] = result
        return AnalysisResponse(success=True, result=result)
    except Exception as e:
        return AnalysisResponse(success=False, error=str(e))


@app.post("/api/analyze/batch", response_model=BatchAnalysisResponse)
async def analyze_batch():
    """Run the pipeline for all loaded leads."""
    leads = list(leads_store.values())
    if not leads:
        raise HTTPException(status_code=400, detail="No leads loaded")

    results, errors = await run_batch_pipeline(leads)
    for r in results:
        results_store[r.lead_id] = r

    return BatchAnalysisResponse(
        success=len(errors) == 0,
        results=results,
        errors=errors,
        total_processed=len(results),
    )


@app.get("/api/results/{lead_id}", response_model=AnalysisResponse)
async def get_result(lead_id: str):
    """Get cached analysis result for a lead."""
    if lead_id in results_store:
        return AnalysisResponse(success=True, result=results_store[lead_id])
    return AnalysisResponse(success=False, error="No analysis results found for this lead")


@app.get("/api/results", response_model=BatchAnalysisResponse)
async def get_all_results():
    """Get all cached analysis results."""
    results = list(results_store.values())
    return BatchAnalysisResponse(
        success=True,
        results=results,
        total_processed=len(results),
    )


# ─── Static Files & Frontend ──────────────────────────────────────────────────

# Mount static directories
if os.path.exists(os.path.join(FRONTEND_DIR, "css")):
    app.mount("/css", StaticFiles(directory=os.path.join(FRONTEND_DIR, "css")), name="css")
if os.path.exists(os.path.join(FRONTEND_DIR, "js")):
    app.mount("/js", StaticFiles(directory=os.path.join(FRONTEND_DIR, "js")), name="js")


@app.get("/")
async def serve_frontend():
    """Serve the main frontend page."""
    index_path = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Frontend not found. API is running at /docs"}
