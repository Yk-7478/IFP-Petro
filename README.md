# 🛢️ IFP Petro — Lead Ghost Detection & Recovery Agent

An AI-powered CRM intelligence system that detects B2B leads at risk of going silent ("ghosting") and automatically generates personalized recovery strategies and outreach messages using a 3-step agentic pipeline powered by Google Gemini.

Built for **IFP Petro**, a recycled base oils provider serving industrial clients across India.

---

## ✨ Features

- **CSV Upload or Mock Data** — Load your CRM leads via drag-and-drop CSV or use pre-built mock data (13 realistic leads)
- **3-Step AI Pipeline** — Sequential agentic workflow where each step feeds the next:
  1. 🔴 **Risk Detection** — Calculates a Ghosting Probability score (0–100%) using temporal decay, signal viscosity, and friction point analysis
  2. 🟡 **Strategy Engine** — Chooses the best recovery manoeuvre (Value-Add / Soft Check-in / Executive Escalation) with justification
  3. 🟢 **Outreach Writer** — Drafts personalized LinkedIn messages and emails with low-friction CTAs
- **Lead Dashboard** — Premium dark-mode UI with glassmorphism cards, risk gauges, temperature bars, and stat pills
- **Single or Batch Analysis** — Analyze one lead at a time or run the pipeline across all leads
- **Risk Filtering** — Filter leads by High / Medium / Low risk or Pending status
- **Copy-to-Clipboard** — One-click copy for generated LinkedIn and email messages

---

## 🖥️ Screenshots

The dashboard displays lead cards with metadata (days since contact, interaction count, channel), a temperature bar, and an "Analyze" button. After analysis, a modal shows tabbed results for Risk / Strategy / Outreach.

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- A [Google Gemini API key](https://aistudio.google.com/apikey) (free tier available)

### 1. Clone / Navigate to the project

```bash
cd "/Users/yashkhot/Desktop/IFP Petro"
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Add your Gemini API key

Edit the `.env` file in the project root:

```env
GEMINI_API_KEY=your_actual_api_key_here
```

### 4. Start the server

```bash
python3 -m uvicorn backend.main:app --reload --port 8000
```

### 5. Open the dashboard

Navigate to **http://localhost:8000** in your browser.

---

## 📁 Project Structure

```
IFP Petro/
├── backend/
│   ├── main.py                  # FastAPI app — endpoints + static file serving
│   ├── config.py                # Gemini client factory + app settings
│   ├── models.py                # Pydantic schemas (LeadData, RiskAnalysis, etc.)
│   ├── agents/
│   │   ├── risk_detector.py     # Step 1 — Ghosting Probability calculator
│   │   ├── strategy_engine.py   # Step 2 — Recovery Manoeuvre selector
│   │   └── outreach_writer.py   # Step 3 — LinkedIn + Email generator
│   ├── services/
│   │   ├── data_ingestion.py    # CSV parsing, cleaning, negative signal detection
│   │   └── pipeline.py          # Orchestrates the 3-step sequential workflow
│   └── mock_data/
│       └── leads.csv            # 13 pre-built mock CRM leads
├── frontend/
│   ├── index.html               # Single-page application
│   ├── css/
│   │   └── styles.css           # Dark-mode design system (glassmorphism)
│   └── js/
│       ├── api.js               # Fetch-based API client
│       ├── components.js        # UI component factories (cards, gauges, modals)
│       └── app.js               # State management + event handlers
├── AGENT_WORKFLOW.md            # Detailed workflow documentation with diagrams
├── .env                         # API keys (gitignored)
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Serves the frontend dashboard |
| `GET` | `/api/health` | Health check |
| `GET` | `/api/leads` | Get all loaded leads |
| `GET` | `/api/leads/mock` | Load/reload mock CRM data |
| `POST` | `/api/leads/upload` | Upload a CSV file with lead data |
| `POST` | `/api/analyze/{lead_id}` | Run full 3-step pipeline for one lead |
| `POST` | `/api/analyze/batch` | Run pipeline for all loaded leads |
| `GET` | `/api/results/{lead_id}` | Get cached analysis result for a lead |
| `GET` | `/api/results` | Get all cached analysis results |

Interactive API docs available at **http://localhost:8000/docs** (Swagger UI).

---

## 🧠 How the Pipeline Works

```
CSV Upload → Data Ingestion → Lead Dashboard
                                     │
                                     ▼ (click "Analyze")
                        ┌────────────────────────┐
                        │  Step 1: Risk Detection │ → Ghosting Score + Signals
                        └───────────┬────────────┘
                                    │
                        ┌───────────▼────────────┐
                        │  Step 2: Strategy Engine│ → Recovery Manoeuvre
                        └───────────┬────────────┘
                                    │
                        ┌───────────▼────────────┐
                        │  Step 3: Outreach Writer│ → LinkedIn + Email
                        └───────────┬────────────┘
                                    │
                                    ▼
                            Results Modal
```

Each step makes a call to **Google Gemini** with carefully engineered prompts. The output of each step is injected as context into the next step's prompt, creating a chain of reasoning.

For full details, see [AGENT_WORKFLOW.md](AGENT_WORKFLOW.md).

---

## 📊 CSV Format

Your CSV should include these columns:

| Column | Type | Required | Description |
|--------|------|----------|-------------|
| `lead_id` | string | ✅ | Unique identifier |
| `name` | string | ✅ | Contact name |
| `company` | string | ✅ | Company name |
| `role` | string | ✅ | Job title |
| `industry` | string | | Industry vertical |
| `email` | string | | Email address |
| `linkedin_url` | string | | LinkedIn profile URL |
| `days_since_last_contact` | int | ✅ | Days since last contact |
| `total_interactions` | int | ✅ | Number of interactions |
| `last_interaction_type` | string | ✅ | Email / Call / LinkedIn / Meeting / WhatsApp |
| `response_length_trend` | string | | Semicolon-separated word counts (e.g. `150;120;80;30`) |
| `topics_discussed` | string | | Semicolon-separated topics |
| `last_topic` | string | | Most recent discussion topic |
| `friction_points` | string | | Semicolon-separated friction points |
| `crm_notes` | string | | Free-text CRM notes |
| `estimated_deal_value` | float | | Deal value in INR lakhs |

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **LLM** | Google Gemini 2.5 Flash | Powers all 3 agents via `google-genai` SDK |
| **Backend** | Python 3 + FastAPI | REST API server, pipeline orchestration |
| **Data** | Pandas | CSV parsing and data cleaning |
| **Validation** | Pydantic | Schema enforcement for inputs and outputs |
| **Frontend** | HTML / CSS / JavaScript | Premium dark-mode SPA dashboard |
| **Server** | Uvicorn | ASGI server with hot-reload |

---

## 📖 Key Concepts

| Concept | Technical Implementation | Physics Metaphor |
|---------|------------------------|------------------|
| Data Ingestion | CSV cleaning, null detection | **Laminar Flow** — finding where smooth communication turns turbulent |
| Risk Detection | LLM pattern recognition on response trends | **Drag Coefficient** — measuring resistance against the sales stroke |
| Strategic Reasoning | LLM decision engine weighing LTV vs risk | **Pivot Turn** — changing direction to maintain momentum |
| Content Generation | Contextual prompt injection for human-sounding messages | **Surface Tension** — breaking the ice without scaring the fish |

---

## ⚠️ Important Notes

- **API Key Required** — The "Analyze" feature requires a valid `GEMINI_API_KEY` in the `.env` file. Without it, data loading and the dashboard work, but analysis calls will fail.
- **In-Memory Storage** — Lead data and analysis results are stored in memory. Restarting the server clears all results (mock data auto-reloads).
- **Rate Limits** — Batch analysis makes 3 Gemini API calls per lead. For 13 leads, that's 39 API calls. The free tier has rate limits; consider analyzing leads individually if you hit throttling.

---

## 📄 License

Internal project for IFP Petro. Not intended for public distribution.
