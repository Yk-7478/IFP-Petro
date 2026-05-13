# IFP Petro — Agent Workflow Documentation

## 1. System Overview

The IFP Petro Lead Ghost Detection & Recovery system is an **AI-powered CRM intelligence tool** that identifies leads at risk of going silent ("ghosting") and automatically generates recovery strategies and personalized outreach messages.

It uses a **Linear Agentic Workflow** — a chain of three specialized AI agents that run sequentially, where each agent's output feeds into the next agent's input. The LLM backbone is **Google Gemini**.

---

## 2. End-to-End Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE (Browser)                     │
│                                                                     │
│   ┌──────────────┐    ┌──────────────────────────────────────────┐  │
│   │   Sidebar     │    │           Lead Dashboard                 │  │
│   │              │    │                                          │  │
│   │ • CSV Upload │    │  ┌────────┐ ┌────────┐ ┌────────┐      │  │
│   │ • Mock Data  │    │  │Lead    │ │Lead    │ │Lead    │ ...  │  │
│   │ • Filters    │    │  │Card #1 │ │Card #2 │ │Card #3 │      │  │
│   │ • Pipeline   │    │  │⚡Analyze│ │⚡Analyze│ │⚡Analyze│      │  │
│   │   Flow       │    │  └────────┘ └────────┘ └────────┘      │  │
│   └──────────────┘    └──────────────────────────────────────────┘  │
└──────────────────────────────┬──────────────────────────────────────┘
                               │ HTTP API Calls
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      FASTAPI BACKEND (Python)                       │
│                                                                     │
│   ┌─────────────┐    ┌──────────────────────────────────────────┐  │
│   │   Data       │    │        Pipeline Orchestrator             │  │
│   │   Ingestion  │───▶│                                          │  │
│   │   Service    │    │   Step 1 ──▶ Step 2 ──▶ Step 3          │  │
│   └─────────────┘    └────────────────┬─────────────────────────┘  │
└───────────────────────────────────────┼─────────────────────────────┘
                                        │ API Calls (3 sequential)
                                        ▼
                            ┌───────────────────────┐
                            │   Google Gemini API    │
                            │   (gemini-2.5-flash)   │
                            └───────────────────────┘
```

---

## 3. The Linear Agentic Pipeline

This is the core engine. When a user clicks **"Analyze"** on a lead, three AI agents run **in sequence**. Each one receives the output of the previous step as additional context.

```
 ╔══════════════════════════════════════════════════════════════════════╗
 ║                    LINEAR AGENTIC WORKFLOW                          ║
 ╠══════════════════════════════════════════════════════════════════════╣
 ║                                                                     ║
 ║   ┌─────────────────┐                                               ║
 ║   │   CRM Lead Data  │  (Name, Company, Response Trends, etc.)     ║
 ║   └────────┬─────────┘                                               ║
 ║            │                                                         ║
 ║            ▼                                                         ║
 ║   ┌─────────────────────────────────────────────┐                   ║
 ║   │  🔴 STEP 1: RISK DETECTION AGENT            │                   ║
 ║   │                                              │                   ║
 ║   │  Role: "Lead Scientist"                      │                   ║
 ║   │  Input: Raw CRM data                         │                   ║
 ║   │  Analysis:                                   │                   ║
 ║   │    • Temporal Decay (contact gap vs 4-day)   │                   ║
 ║   │    • Signal Viscosity (response shortening)  │                   ║
 ║   │    • Friction Points (pricing/compliance)    │                   ║
 ║   │  Output: Risk Score (0-100%), Signals,       │                   ║
 ║   │          Entropy Level (Low/Medium/High)     │                   ║
 ║   └────────┬────────────────────────────────────┘                   ║
 ║            │                                                         ║
 ║            ▼                                                         ║
 ║   ┌─────────────────────────────────────────────┐                   ║
 ║   │  🟡 STEP 2: STRATEGY ENGINE AGENT           │                   ║
 ║   │                                              │                   ║
 ║   │  Role: "Senior B2B Sales Strategist"         │                   ║
 ║   │  Input: CRM data + Risk Analysis             │                   ║
 ║   │  Decision: Choose ONE recovery manoeuvre:     │                   ║
 ║   │    📄 The Value-Add (technical whitepaper)   │                   ║
 ║   │    👋 The Soft Check-in (low-pressure msg)   │                   ║
 ║   │    📈 Executive Escalation (manager reach)   │                   ║
 ║   │  Output: Chosen strategy + justification     │                   ║
 ║   └────────┬────────────────────────────────────┘                   ║
 ║            │                                                         ║
 ║            ▼                                                         ║
 ║   ┌─────────────────────────────────────────────┐                   ║
 ║   │  🟢 STEP 3: OUTREACH WRITER AGENT           │                   ║
 ║   │                                              │                   ║
 ║   │  Role: "Communications Specialist"           │                   ║
 ║   │  Input: CRM data + Risk + Strategy           │                   ║
 ║   │  Constraints:                                │                   ║
 ║   │    • Don't sound like a bot                  │                   ║
 ║   │    • Reference specific tech details         │                   ║
 ║   │    • Low-friction call-to-action             │                   ║
 ║   │  Output: LinkedIn message + Email            │                   ║
 ║   └────────┬────────────────────────────────────┘                   ║
 ║            │                                                         ║
 ║            ▼                                                         ║
 ║   ┌─────────────────┐                                               ║
 ║   │  Pipeline Result │  (Risk + Strategy + Messages)               ║
 ║   └─────────────────┘                                               ║
 ║                                                                     ║
 ╚══════════════════════════════════════════════════════════════════════╝
```

---

## 4. Detailed Process Breakdown

### Phase 1: Data Ingestion ("Laminar Flow")

**What happens:** The user uploads a CSV file or loads mock data. The system parses, cleans, and validates the CRM records.

**Physics Metaphor — Laminar Flow:** Just like smooth, undisturbed fluid flow, this step identifies where the communication stream was flowing smoothly and where it started turning turbulent.

```
CSV/JSON File
     │
     ▼
┌──────────────────┐
│  Parse with       │
│  Pandas            │
└────────┬──────────┘
         │
         ▼
┌──────────────────┐     ┌──────────────────────────────────────┐
│  Clean Data       │     │  Cleaning Rules:                     │
│  • Fill nulls     │────▶│  • Numeric fields → default to 0    │
│  • Normalize      │     │  • Strip whitespace                  │
│  • Validate types │     │  • Parse semicolon-separated lists   │
└────────┬──────────┘     └──────────────────────────────────────┘
         │
         ▼
┌──────────────────┐
│  Identify         │
│  Negative Signals │─── "Where does laminar flow turn turbulent?"
│  (pre-analysis)   │
└────────┬──────────┘
         │
         ▼
   List of LeadData
   objects ready for
   the pipeline
```

**Negative Signals detected at this stage:**
- Empty response history (data gap)
- Response length declining to 0 (communication ceased)
- Contact gap > 2.5× the standard 4-day B2B cycle
- Unresolved critical friction points (Pricing, Compliance)
- Low interaction count with long silence

---

### Phase 2: Risk Detection — Step 1 ("Drag Coefficient")

**What happens:** The Gemini LLM analyzes each lead's data using a structured framework to calculate a Ghosting Probability score.

**Physics Metaphor — Drag Coefficient:** In swimming, the drag coefficient measures how much water resistance a swimmer faces. Here, it measures how much *resistance* the lead is putting up against the sales team's efforts.

```
              ┌───────────────────────────────────────────┐
              │         RISK DETECTION FRAMEWORK          │
              ├───────────────────────────────────────────┤
              │                                           │
              │  ┌─────────────────────────────────────┐  │
              │  │  1. TEMPORAL DECAY                   │  │
              │  │                                      │  │
              │  │  days_since_last_contact              │  │
              │  │  vs. 4-day B2B standard cycle        │  │
              │  │                                      │  │
              │  │  0-4 days  → Normal     (Low risk)   │  │
              │  │  5-8 days  → Mild decay (Med risk)   │  │
              │  │  9-14 days → Significant (High risk) │  │
              │  │  15+ days  → Critical   (Very high)  │  │
              │  └─────────────────────────────────────┘  │
              │                    +                       │
              │  ┌─────────────────────────────────────┐  │
              │  │  2. SIGNAL VISCOSITY                 │  │
              │  │                                      │  │
              │  │  Response length trend analysis:     │  │
              │  │                                      │  │
              │  │  150 → 120 → 80 → 30 → 0            │  │
              │  │   ▓▓▓▓▓▓   ▓▓▓▓   ▓▓   ▓   ·       │  │
              │  │   "Viscosity decreasing — interest   │  │
              │  │    is thinning out"                   │  │
              │  └─────────────────────────────────────┘  │
              │                    +                       │
              │  ┌─────────────────────────────────────┐  │
              │  │  3. FRICTION POINTS                  │  │
              │  │                                      │  │
              │  │  Critical friction → silence?        │  │
              │  │  • Pricing asked → no reply = shock  │  │
              │  │  • Compliance asked → no reply = fear│  │
              │  │  • Tech specs asked → no reply =     │  │
              │  │    quality doubts                     │  │
              │  └─────────────────────────────────────┘  │
              │                    ↓                       │
              │         Risk Score: 0-100%                 │
              │         Entropy: Low / Medium / High       │
              │         Ghosting Signals: [list]           │
              └───────────────────────────────────────────┘
```

---

### Phase 3: Strategic Recovery — Step 2 ("The Pivot Turn")

**What happens:** Based on the risk assessment, the LLM acts as a decision engine to choose the best recovery approach. It weighs the lead's role, deal value, and specific friction points.

**Physics Metaphor — The Pivot Turn:** In competitive swimming, a well-executed pivot turn at the wall maintains momentum. A poorly-timed turn loses speed. This step is about knowing *when and how* to change direction.

```
                   Risk Score + Lead Data
                          │
                          ▼
          ┌───────────────────────────────┐
          │     DECISION MATRIX            │
          │                                │
          │  Lead's Role ──────────┐       │
          │  Deal Value ($) ───────┤       │
          │  Friction Points ──────┤       │
          │  Relationship Depth ───┘       │
          │            │                   │
          │            ▼                   │
          │  ┌──────────────────────┐      │
          │  │ Is the lead          │      │
          │  │ TECHNICAL?           │      │
          │  └───┬────────────┬────┘      │
          │      │YES         │NO         │
          │      ▼            ▼           │
          │  ┌────────┐  ┌──────────┐    │
          │  │Quality/ │  │Commercial│    │
          │  │Spec     │  │concerns? │    │
          │  │concerns?│  └──┬───┬──┘    │
          │  └──┬──┬──┘     │   │        │
          │     │  │        │   │        │
          └─────┼──┼────────┼───┼────────┘
                │  │        │   │
                ▼  ▼        ▼   ▼
    ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐
    │  📄 VALUE-ADD │ │ 👋 SOFT      │ │ 📈 EXECUTIVE     │
    │              │ │ CHECK-IN     │ │ ESCALATION       │
    │ Send a       │ │ Low-pressure │ │ Senior manager   │
    │ technical    │ │ message.     │ │ reaches out      │
    │ whitepaper   │ │ Acknowledge  │ │ with a special   │
    │ or lab       │ │ they're busy.│ │ offer or         │
    │ report.      │ │ No sales     │ │ partnership      │
    │              │ │ pitch.       │ │ proposal.        │
    │ Best for:    │ │ Best for:    │ │ Best for:        │
    │ Tech leads   │ │ Internal     │ │ High-value       │
    │ with quality │ │ blockers     │ │ stalled deals    │
    │ concerns     │ │ (budget,     │ │ needing C-level  │
    │              │ │ restructure) │ │ unblocking       │
    └──────────────┘ └──────────────┘ └──────────────────┘
```

---

### Phase 4: Personalized Outreach — Step 3 ("Surface Tension")

**What happens:** The LLM generates two personalized messages (LinkedIn + Email) using the full context from all previous steps.

**Physics Metaphor — Surface Tension:** When fishing, you want to break the water's surface tension gently — a big splash scares the fish away. Similarly, the outreach must re-engage the lead without being aggressive.

```
     Full Context (Lead + Risk + Strategy)
                    │
                    ▼
     ┌──────────────────────────────────────┐
     │      CONTENT GENERATION ENGINE       │
     │                                      │
     │  Contextual Injection:               │
     │  • Lead's name, company, role        │
     │  • Their specific technical interest  │
     │    (TBN, Flash Point, Viscosity...)   │
     │  • Their friction points              │
     │  • The chosen recovery strategy       │
     │                                      │
     │  Hard Constraints:                   │
     │  ┌────────────────────────────────┐  │
     │  │ ✗ No bot-like phrases          │  │
     │  │   "Hope this finds you well"   │  │
     │  │   "Just touching base"         │  │
     │  │   "Circling back"              │  │
     │  │                                │  │
     │  │ ✓ Reference specific details   │  │
     │  │   "Your question about the     │  │
     │  │    Total Base Number specs..." │  │
     │  │                                │  │
     │  │ ✓ Low-friction CTA             │  │
     │  │   "Can I send a 1-page spec    │  │
     │  │    sheet?"                      │  │
     │  │   NOT "Can we do an hour       │  │
     │  │   meeting?"                    │  │
     │  └────────────────────────────────┘  │
     └──────────┬───────────────┬───────────┘
                │               │
                ▼               ▼
     ┌──────────────┐  ┌────────────────┐
     │  💬 LinkedIn  │  │  📧 Email      │
     │  Message     │  │               │
     │  (< 300 char │  │  Subject +    │
     │   or InMail) │  │  Body (3-4    │
     │              │  │  paragraphs)  │
     └──────────────┘  └────────────────┘
```

---

## 5. Data Flow Summary

```
┌─────────┐     ┌───────────┐     ┌───────────┐     ┌───────────┐     ┌──────────┐
│  CSV     │     │  Step 1   │     │  Step 2   │     │  Step 3   │     │ Results  │
│  Upload  │────▶│  RISK     │────▶│  STRATEGY │────▶│  OUTREACH │────▶│ Display  │
│          │     │  DETECT   │     │  ENGINE   │     │  WRITER   │     │          │
└─────────┘     └───────────┘     └───────────┘     └───────────┘     └──────────┘
                     │                  │                  │
                     │                  │                  │
               Gemini Call #1    Gemini Call #2     Gemini Call #3
               (Analyze data)   (Choose action)   (Write messages)
                     │                  │                  │
                     ▼                  ▼                  ▼
              ┌─────────────┐  ┌──────────────┐  ┌──────────────┐
              │ Risk: 72%   │  │ Manoeuvre:    │  │ LinkedIn msg │
              │ Entropy:High│  │ "Soft        │  │ Email draft  │
              │ Signals: [..]│  │  Check-in"  │  │ (personalized│
              └─────────────┘  └──────────────┘  │  + low CTA)  │
                                                  └──────────────┘
```

---

## 6. Example: Tracing a Lead Through the Pipeline

**Lead:** Priya Venkatesh, Procurement Manager at BPCL

| Stage | What Happens | Output |
|-------|-------------|--------|
| **Data Ingestion** | CSV parsed. Response trend: `200→180→120→80→30→0`. Friction: Pricing, Budget Approval. | `LeadData` object with 7 interactions, 8 days silent |
| **Step 1: Risk** | Temporal decay: 8 days = 2× cycle. Signal viscosity: steady decline to 0. Friction: Pricing concern → silence. | Risk Score: **78%**, Entropy: **High** |
| **Step 2: Strategy** | Role is Procurement (commercial). Stuck in budget approval. High deal value (₹72L). Hard sell would backfire. | **Soft Check-in** — acknowledge internal process delays |
| **Step 3: Outreach** | Reference the volume pricing discussion. CTA: "Happy to share an updated pricing sheet if the numbers have shifted." | LinkedIn message + Email with empathetic tone |

---

## 7. Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **LLM** | Google Gemini 2.5 Flash | Powers all 3 agents via `google-genai` SDK |
| **Backend** | Python + FastAPI | REST API server, pipeline orchestration |
| **Data** | Pandas | CSV parsing and data cleaning |
| **Validation** | Pydantic | Schema validation for all inputs/outputs |
| **Frontend** | Vanilla HTML/CSS/JS | Premium dark-mode SPA dashboard |
| **Server** | Uvicorn | ASGI server with hot-reload |
