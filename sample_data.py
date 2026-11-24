"""
sample_data.py — WattWise Sample / Demo Data Generator
Generates realistic synthetic electricity consumption and appliance data.
All data is clearly labeled as synthetic demonstration data.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


# Seed for reproducibility
RANDOM_SEED = 42


def generate_sample_consumption(n_months: int = 18) -> list[dict]:
    """
    Generate realistic monthly electricity consumption records.

    Patterns incorporated:
    - Seasonal variation (higher in summer/winter)
    - Random noise for realism
    - Occasional high-consumption anomaly

    Returns:
        List of dicts suitable for bulk_insert_consumption()
    """
    rng = np.random.default_rng(RANDOM_SEED)

    # Start 18 months ago
    start_date = datetime.today().replace(day=15)
    for _ in range(n_months - 1):
        start_date = (start_date.replace(day=1) - timedelta(days=1)).replace(day=15)

    records = []
    base_kwh = 280  # Average household base consumption
    tariff = 6.50   # ₹ per kWh

    for i in range(n_months):
        # Advance one month per iteration
        record_date = (start_date.replace(day=1) + pd.DateOffset(months=i)).replace(day=15)
        month = record_date.month

        # Seasonal multiplier: peaks in summer (Apr–Jun) and winter (Dec–Jan)
        if month in [4, 5, 6]:        # Summer — high AC usage
            seasonal_mult = 1.35
        elif month in [12, 1]:         # Winter — heating
            seasonal_mult = 1.15
        elif month in [7, 8, 9]:       # Monsoon — moderate
            seasonal_mult = 0.90
        else:                          # Spring/autumn — baseline
            seasonal_mult = 1.00

        # Add random noise (±15%)
        noise = rng.uniform(0.85, 1.15)

        # Occasional anomaly: spike to ~2× consumption
        is_anomaly = rng.random() < 0.08  # 8% chance
        anomaly_mult = rng.uniform(1.7, 2.2) if is_anomaly else 1.0

        kwh = round(base_kwh * seasonal_mult * noise * anomaly_mult, 1)

        # Slight tariff variation over time (annual revision)
        year_offset = record_date.year - datetime.today().year
        adjusted_tariff = round(tariff + (year_offset * 0.15), 2)

        records.append({
            "date": record_date.strftime("%Y-%m-%d"),
            "kwh": kwh,
            "tariff": max(5.0, adjusted_tariff),
            "category": "Residential",
            "notes": (
                "Anomaly (Demo)" if is_anomaly
                else f"{'Summer' if month in [4,5,6] else 'Winter' if month in [12,1] else 'Regular'} — Demo Data"
            ),
        })

    return records


def generate_sample_appliances() -> list[dict]:
    """
    Generate a realistic set of household appliances for demonstration.

    Returns:
        List of dicts suitable for bulk_insert_appliances()
    """
    appliances = [
        # name, power_watts, quantity, hours_per_day, days_per_month, category
        ("Air Conditioner (1.5 Ton)", 1500, 1, 8.0,  30, "Cooling"),
        ("Refrigerator (350L)",        180,  1, 24.0, 30, "Kitchen"),
        ("Washing Machine",            800,  1, 1.5,  20, "Laundry"),
        ("LED TV (55\")",               120,  1, 5.0,  30, "Entertainment"),
        ("Ceiling Fan",                 75,  4, 10.0, 30, "Ventilation"),
        ("LED Lights",                  10, 10, 6.0,  30, "Lighting"),
        ("Water Heater (Geyser)",      2000,  1, 1.0,  25, "Water Heating"),
        ("Laptop",                       65,  2, 6.0,  26, "Electronics"),
        ("Microwave Oven",             1200,  1, 0.5,  25, "Kitchen"),
        ("Induction Cooktop",          1800,  1, 1.5,  30, "Kitchen"),
        ("Wi-Fi Router",                 15,  1, 24.0, 30, "Electronics"),
        ("Desktop Computer",            300,  1, 4.0,  24, "Electronics"),
        ("Iron",                       1000,  1, 0.5,  16, "Appliances"),
        ("Electric Kettle",            1500,  1, 0.3,  30, "Kitchen"),
    ]

    records = []
    for name, watts, qty, hrs, days, cat in appliances:
        records.append({
            "name": name,
            "power_watts": watts,
            "quantity": qty,
            "hours_per_day": hrs,
            "days_per_month": days,
            "category": cat,
            "notes": "Demo Data — WattWise Sample",
        })
    return records


def load_sample_data(db_module) -> tuple[int, int]:
    """
    Load sample consumption and appliance data into the database.

    Args:
        db_module: The database module (import database)

    Returns:
        (consumption_records_loaded, appliance_records_loaded)
    """
    consumption_records = generate_sample_consumption()
    appliance_records = generate_sample_appliances()

    c_success, _ = db_module.bulk_insert_consumption(consumption_records, is_sample=1)
    a_success, _ = db_module.bulk_insert_appliances(appliance_records, is_sample=1)

    return c_success, a_success
