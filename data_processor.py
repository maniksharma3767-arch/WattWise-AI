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


def compute_advanced_analytics(df: pd.DataFrame) -> dict:
    """
    Perform comprehensive electricity consumption analytics using Pandas and NumPy.

    Returns:
        dict containing:
          - summary: total, daily avg, monthly avg, max/min records, std, median
          - mom_df: Month-over-Month changes and percentage increases/decreases
          - seasonal_df: Seasonal consumption breakdown (Summer, Monsoon, Winter, Spring/Autumn)
          - category_df: Consumption breakdown by category
          - peak_periods: Top peak consumption records
          - trends: Rolling averages (3-period, 7-period)
    """
    if df is None or df.empty:
        return {
            "summary": {
                "total_kwh": 0.0,
                "avg_daily_kwh": 0.0,
                "avg_monthly_kwh": 0.0,
                "max_kwh": 0.0,
                "max_date": "N/A",
                "min_kwh": 0.0,
                "min_date": "N/A",
                "std_kwh": 0.0,
                "median_kwh": 0.0,
                "total_bill": 0.0,
                "record_count": 0,
            },
            "mom_df": pd.DataFrame(),
            "seasonal_df": pd.DataFrame(),
            "category_df": pd.DataFrame(),
            "peak_periods": pd.DataFrame(),
            "trend_df": pd.DataFrame(),
        }

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)
    df["bill"] = df["kwh"] * df["tariff"]
    df["month"] = df["date"].dt.strftime("%Y-%m")
    df["month_name"] = df["date"].dt.strftime("%b %Y")

    total_kwh = float(df["kwh"].sum())
    total_bill = float(df["bill"].sum())
    record_count = len(df)
    avg_daily_kwh = float(df["kwh"].mean())
    std_kwh = float(df["kwh"].std()) if len(df) > 1 else 0.0
    median_kwh = float(df["kwh"].median())

    # Max and min records
    max_idx = df["kwh"].idxmax()
    min_idx = df["kwh"].idxmin()
    max_record = df.loc[max_idx]
    min_record = df.loc[min_idx]

    # Unique months covered
    months_count = df["month"].nunique()
    avg_monthly_kwh = total_kwh / months_count if months_count > 0 else total_kwh

    summary = {
        "total_kwh": round(total_kwh, 2),
        "avg_daily_kwh": round(avg_daily_kwh, 2),
        "avg_monthly_kwh": round(avg_monthly_kwh, 2),
        "max_kwh": round(float(max_record["kwh"]), 2),
        "max_date": max_record["date"].strftime("%Y-%m-%d"),
        "max_category": str(max_record.get("category", "General")),
        "min_kwh": round(float(min_record["kwh"]), 2),
        "min_date": min_record["date"].strftime("%Y-%m-%d"),
        "min_category": str(min_record.get("category", "General")),
        "std_kwh": round(std_kwh, 2),
        "median_kwh": round(median_kwh, 2),
        "total_bill": round(total_bill, 2),
        "record_count": record_count,
        "months_covered": months_count,
    }

    # Month-over-Month (MoM) Analysis
    monthly_agg = df.groupby(["month", "month_name"]).agg(
        total_kwh=("kwh", "sum"),
        avg_kwh=("kwh", "mean"),
        total_bill=("bill", "sum"),
        records=("kwh", "count")
    ).reset_index().sort_values("month")

    monthly_agg["prev_kwh"] = monthly_agg["total_kwh"].shift(1)
    monthly_agg["mom_change_kwh"] = (monthly_agg["total_kwh"] - monthly_agg["prev_kwh"]).round(2)
    monthly_agg["mom_pct_change"] = np.where(
        monthly_agg["prev_kwh"].fillna(0) > 0,
        ((monthly_agg["total_kwh"] - monthly_agg["prev_kwh"]) / monthly_agg["prev_kwh"] * 100).round(1),
        0.0
    )

    # Seasonal Analysis
    def assign_season(m: int) -> str:
        if m in [4, 5, 6]:
            return "Summer (Apr-Jun)"
        elif m in [7, 8, 9]:
            return "Monsoon (Jul-Sep)"
        elif m in [12, 1, 2]:
            return "Winter (Dec-Feb)"
        else:
            return "Spring/Autumn (Mar, Oct, Nov)"

    df["season"] = df["date"].dt.month.apply(assign_season)
    seasonal_agg = df.groupby("season").agg(
        total_kwh=("kwh", "sum"),
        avg_kwh=("kwh", "mean"),
        records=("kwh", "count")
    ).reset_index()
    if total_kwh > 0:
        seasonal_agg["share_pct"] = ((seasonal_agg["total_kwh"] / total_kwh) * 100).round(1)
    else:
        seasonal_agg["share_pct"] = 0.0

    # Category Analysis
    category_agg = df.groupby("category").agg(
        total_kwh=("kwh", "sum"),
        avg_kwh=("kwh", "mean"),
        records=("kwh", "count")
    ).reset_index()
    if total_kwh > 0:
        category_agg["share_pct"] = ((category_agg["total_kwh"] / total_kwh) * 100).round(1)
    else:
        category_agg["share_pct"] = 0.0

    # Trend with rolling averages
    trend_df = df[["date", "kwh", "tariff", "category"]].copy()
    trend_df["rolling_3"] = trend_df["kwh"].rolling(window=3, min_periods=1).mean().round(2)
    trend_df["rolling_7"] = trend_df["kwh"].rolling(window=7, min_periods=1).mean().round(2)

    # Peak Periods (Top 5)
    peak_periods = df.nlargest(min(5, len(df)), "kwh")[["date", "kwh", "tariff", "category", "notes"]].copy()
    peak_periods["deviation_from_median_pct"] = np.where(
        median_kwh > 0,
        ((peak_periods["kwh"] - median_kwh) / median_kwh * 100).round(1),
        0.0
    )

    return {
        "summary": summary,
        "mom_df": monthly_agg,
        "seasonal_df": seasonal_agg,
        "category_df": category_agg,
        "peak_periods": peak_periods,
        "trend_df": trend_df,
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
