"""
Data Ingestion Service for IFP Petro Lead Ghost Detection system.
Handles CSV parsing, data cleaning, and conversion to LeadData objects.
"""

import io
import os
import pandas as pd
from typing import Optional
from backend.models import LeadData


def _parse_list_field(value: str) -> list[str]:
    """Parse semicolon-separated string into a list of strings."""
    if pd.isna(value) or not value or str(value).strip() == "":
        return []
    return [item.strip() for item in str(value).split(";") if item.strip()]


def _parse_int_list_field(value: str) -> list[int]:
    """Parse semicolon-separated string into a list of integers."""
    if pd.isna(value) or not value or str(value).strip() == "":
        return []
    try:
        return [int(item.strip()) for item in str(value).split(";") if item.strip()]
    except ValueError:
        return []


def _clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and normalize the dataframe."""
    # Strip whitespace from column names
    df.columns = df.columns.str.strip()

    # Strip whitespace from string columns
    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].str.strip() if hasattr(df[col], "str") else df[col]

    # Fill missing numeric fields
    df["days_since_last_contact"] = pd.to_numeric(
        df.get("days_since_last_contact", 0), errors="coerce"
    ).fillna(0).astype(int)

    df["total_interactions"] = pd.to_numeric(
        df.get("total_interactions", 0), errors="coerce"
    ).fillna(0).astype(int)

    df["estimated_deal_value"] = pd.to_numeric(
        df.get("estimated_deal_value", 0), errors="coerce"
    ).fillna(0)

    return df


def dataframe_to_leads(df: pd.DataFrame) -> list[LeadData]:
    """Convert a cleaned DataFrame into a list of LeadData objects."""
    df = _clean_dataframe(df)
    leads = []

    for _, row in df.iterrows():
        try:
            lead = LeadData(
                lead_id=str(row.get("lead_id", "")),
                name=str(row.get("name", "Unknown")),
                company=str(row.get("company", "Unknown")),
                role=str(row.get("role", "Unknown")),
                industry=str(row.get("industry", "Oil & Gas")),
                email=str(row.get("email", "")) if pd.notna(row.get("email")) else None,
                linkedin_url=str(row.get("linkedin_url", "")) if pd.notna(row.get("linkedin_url")) else None,
                days_since_last_contact=int(row.get("days_since_last_contact", 0)),
                total_interactions=int(row.get("total_interactions", 0)),
                last_interaction_type=str(row.get("last_interaction_type", "Email")),
                response_length_trend=_parse_int_list_field(
                    row.get("response_length_trend", "")
                ),
                topics_discussed=_parse_list_field(row.get("topics_discussed", "")),
                last_topic=str(row.get("last_topic", "")) if pd.notna(row.get("last_topic")) else None,
                friction_points=_parse_list_field(row.get("friction_points", "")),
                crm_notes=str(row.get("crm_notes", "")) if pd.notna(row.get("crm_notes")) else None,
                estimated_deal_value=float(row.get("estimated_deal_value", 0)) if pd.notna(row.get("estimated_deal_value")) else None,
            )
            leads.append(lead)
        except Exception as e:
            print(f"Warning: Skipping row due to error: {e}")
            continue

    return leads


def parse_csv_content(content: bytes) -> list[LeadData]:
    """Parse CSV file content (bytes) into LeadData objects."""
    df = pd.read_csv(io.BytesIO(content))
    return dataframe_to_leads(df)


def load_mock_data() -> list[LeadData]:
    """Load the pre-built mock CRM data."""
    mock_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "mock_data",
        "leads.csv"
    )
    if not os.path.exists(mock_path):
        raise FileNotFoundError(f"Mock data file not found: {mock_path}")
    df = pd.read_csv(mock_path)
    return dataframe_to_leads(df)


def identify_negative_signals(lead: LeadData) -> list[str]:
    """
    Identify negative signals in a lead's data (the 'Laminar Flow' analysis).
    Finds where smooth communication turns turbulent.
    """
    signals = []

    # Check for null/empty response fields
    if not lead.response_length_trend:
        signals.append("No response history available — possible data gap")

    # Check for declining response lengths
    if len(lead.response_length_trend) >= 2:
        trend = lead.response_length_trend
        if trend[-1] == 0:
            signals.append("Last response was empty (0 words) — communication has ceased")
        elif len(trend) >= 3:
            declines = sum(1 for i in range(1, len(trend)) if trend[i] < trend[i-1])
            if declines >= len(trend) - 1:
                signals.append(f"Response length declining consistently: {' → '.join(map(str, trend))} words")

    # Check for high days since contact
    if lead.days_since_last_contact > 10:
        signals.append(f"No contact for {lead.days_since_last_contact} days (>{2.5}x standard B2B cycle)")
    elif lead.days_since_last_contact > 4:
        signals.append(f"Contact gap of {lead.days_since_last_contact} days exceeds 4-day B2B cycle")

    # Check for friction points with no follow-up
    critical_frictions = {"Pricing", "Waste Regulation Compliance", "Budget Approval", "Board Approval"}
    active_frictions = set(lead.friction_points) & critical_frictions
    if active_frictions and lead.days_since_last_contact > 4:
        signals.append(f"Unresolved friction points: {', '.join(active_frictions)}")

    # Check for empty topics
    if not lead.topics_discussed:
        signals.append("No topics discussed — very shallow engagement")

    # Check for low interaction count with high days gap
    if lead.total_interactions <= 2 and lead.days_since_last_contact > 7:
        signals.append("Low interaction count with extended silence — weak relationship foundation")

    return signals
