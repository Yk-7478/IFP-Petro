"""
Configuration module for IFP Petro Lead Ghost Detection system.
Loads environment variables and initializes the Gemini client.
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Load environment variables from .env file (explicit path to project root)
_env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=_env_path, override=True)

# ─── Gemini Configuration ─────────────────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-2.5-flash"
GEMINI_TEMPERATURE = 0.7
GEMINI_MAX_TOKENS = 4096

# ─── Application Constants ────────────────────────────────────────────────────
B2B_STANDARD_CYCLE_DAYS = 4  # Standard B2B sales follow-up cycle
RISK_THRESHOLDS = {
    "low": 30,
    "medium": 60,
    "high": 100,
}

def get_gemini_client() -> genai.Client:
    """Create and return a configured Gemini client."""
    if not GEMINI_API_KEY or GEMINI_API_KEY == "your_gemini_api_key_here":
        raise ValueError(
            "GEMINI_API_KEY is not set. "
            "Please add your key to the .env file. "
            "Get one from: https://aistudio.google.com/apikey"
        )
    return genai.Client(api_key=GEMINI_API_KEY)
