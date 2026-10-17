"""
data_processor.py — WattWise Data Processing Utilities
Handles CSV validation, cleaning, and common DataFrame transformations.
"""

import pandas as pd
import numpy as np
from io import StringIO
from datetime import datetime

# Required columns for a valid consumption CSV
REQUIRED_COLUMNS = {"date", "kwh", "tariff"}

# All valid columns (extras are accepted but optional)
VALID_COLUMNS = {"date", "kwh", "tariff", "category", "notes"}

VALID_CATEGORIES = [
    "General", "Residential", "Commercial", "Industrial",
    "Agricultural", "Other"
]


def validate_csv(file_content: bytes) -> tuple[pd.DataFrame | None, list[str]]:
    """
    Validate an uploaded CSV file.
    Returns (cleaned_DataFrame, list_of_error_messages).
    If errors is empty, the DataFrame is valid.
    """
    errors = []

    # Try to parse the CSV
    try:
        df = pd.read_csv(StringIO(file_content.decode("utf-8")))
    except UnicodeDecodeError:
        try:
            df = pd.read_csv(StringIO(file_content.decode("latin-1")))
        except Exception as e:
            return None, [f"Cannot read CSV file: {e}"]
    except Exception as e:
        return None, [f"CSV parsing error: {e}"]

    # Normalize column names
    df.columns = df.columns.str.strip().str.lower()

    # Check required columns
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        return None, [f"Missing required columns: {', '.join(sorted(missing))}. "
                      f"Required: date, kwh, tariff"]

    # Drop completely empty rows
    df.dropna(how="all", inplace=True)

    if df.empty:
        return None, ["CSV file is empty after removing blank rows."]

    # Validate date column
    bad_dates = []
    parsed_dates = []
    for i, val in enumerate(df["date"]):
        try:
            parsed = pd.to_datetime(val)
            parsed_dates.append(parsed)
        except Exception:
            bad_dates.append(f"Row {i+2}: invalid date '{val}'")
            parsed_dates.append(pd.NaT)

    if bad_dates:
        errors.extend(bad_dates[:5])  # Show only first 5 bad dates
        if len(bad_dates) > 5:
            errors.append(f"... and {len(bad_dates)-5} more invalid date rows.")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])  # Drop rows with unparseable dates

    # Validate kwh column
    df["kwh"] = pd.to_numeric(df["kwh"], errors="coerce")
    negative_kwh = df[df["kwh"] < 0]
    if not negative_kwh.empty:
        errors.append(f"{len(negative_kwh)} rows have negative kWh values — these will be removed.")
    df = df[df["kwh"] >= 0].dropna(subset=["kwh"])

    # Validate tariff column
    df["tariff"] = pd.to_numeric(df["tariff"], errors="coerce")
    bad_tariff = df[df["tariff"] <= 0]
    if not bad_tariff.empty:
        errors.append(f"{len(bad_tariff)} rows have zero or negative tariff — these will be removed.")
    df = df[df["tariff"] > 0].dropna(subset=["tariff"])

    # Fill optional columns with defaults
    if "category" not in df.columns:
        df["category"] = "General"
    else:
        df["category"] = df["category"].fillna("General")
        df["category"] = df["category"].apply(
            lambda x: x if x in VALID_CATEGORIES else "General"
        )

    if "notes" not in df.columns:
        df["notes"] = ""
    else:
        df["notes"] = df["notes"].fillna("")

    # Format date as string for storage
    df["date"] = df["date"].dt.strftime("%Y-%m-%d")

    # Check for duplicates (same date)
    dupes = df[df.duplicated(subset=["date"], keep="first")]
    if not dupes.empty:
        errors.append(f"{len(dupes)} duplicate date(s) found — only the first occurrence will be kept.")
        df = df.drop_duplicates(subset=["date"], keep="first")

    if df.empty:
        return None, errors + ["No valid rows remain after validation."]

    return df, errors


def compute_kpi(df: pd.DataFrame) -> dict:
    """
    Compute key performance indicators from a consumption DataFrame.
    Returns a dict with summary statistics.
    """
    if df.empty:
        return {
            "total_kwh": 0.0,
            "avg_daily_kwh": 0.0,
            "total_bill": 0.0,
            "record_count": 0,
            "latest_kwh": 0.0,
            "latest_bill": 0.0,
            "months_covered": 0,
            "avg_monthly_kwh": 0.0,
        }

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["bill"] = df["kwh"] * df["tariff"]
    df["month"] = df["date"].dt.to_period("M").astype(str)

    total_kwh = df["kwh"].sum()
    total_bill = df["bill"].sum()
    record_count = len(df)
    avg_daily_kwh = df["kwh"].mean()

    # Date range for averaging
    date_range_days = max((df["date"].max() - df["date"].min()).days + 1, 1)

    months = df["month"].nunique()
    avg_monthly_kwh = total_kwh / months if months > 0 else 0

    latest = df.sort_values("date").iloc[-1]
    latest_kwh = latest["kwh"]
    latest_bill = latest["bill"]

    return {
        "total_kwh": round(total_kwh, 2),
        "avg_daily_kwh": round(avg_daily_kwh, 2),
        "total_bill": round(total_bill, 2),
        "record_count": record_count,
        "latest_kwh": round(latest_kwh, 2),
        "latest_bill": round(latest_bill, 2),
        "months_covered": months,
        "avg_monthly_kwh": round(avg_monthly_kwh, 2),
    }


def compute_period_change(df: pd.DataFrame) -> float:
    """
    Compute percentage change in consumption between the latest
    and previous month. Returns 0.0 if not enough data.
    """
    if df.empty:
        return 0.0

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M")

    monthly = df.groupby("month")["kwh"].sum().sort_index()

    if len(monthly) < 2:
        return 0.0

    prev = monthly.iloc[-2]
    curr = monthly.iloc[-1]

    if prev == 0:
        return 0.0

    return round(((curr - prev) / prev) * 100, 1)


def get_sample_csv_template() -> str:
    """Return a CSV string with sample template rows."""
    return """date,kwh,tariff,category,notes
2024-01-15,320.5,6.50,Residential,January billing
2024-02-15,285.0,6.50,Residential,February billing
2024-03-15,260.0,6.75,Residential,March billing
"""


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Convert a DataFrame to CSV bytes for download."""
    return df.to_csv(index=False).encode("utf-8")
