"""
bill_calculator.py — WattWise Bill Calculation Module
Handles electricity bill estimation, tariff slabs, and appliance energy calculation.
"""

import pandas as pd


# ─── SIMPLE FLAT-RATE BILL ────────────────────────────────────────────────────

def calculate_simple_bill(kwh: float, tariff_per_unit: float) -> dict:
    """
    Calculate a simple flat-rate electricity bill.
    Formula: Bill = kWh × Tariff per Unit

    Args:
        kwh: Electricity consumption in kilowatt-hours
        tariff_per_unit: Cost per kWh in ₹

    Returns:
        dict with breakdown details
    """
    if kwh < 0:
        raise ValueError("Consumption (kWh) cannot be negative.")
    if tariff_per_unit <= 0:
        raise ValueError("Tariff per unit must be greater than zero.")

    energy_charge = round(kwh * tariff_per_unit, 2)

    return {
        "consumption_kwh": round(kwh, 2),
        "tariff_per_unit": round(tariff_per_unit, 2),
        "energy_charge": energy_charge,
        "total_bill": energy_charge,
        "method": "Flat Rate",
        "note": (
            "This is a basic estimate using a flat tariff rate. "
            "Actual bills may include fixed charges, fuel surcharge, "
            "taxes (GST/cess), subsidies, and progressive tariff slabs."
        ),
    }


# ─── TIERED / SLAB-BASED BILL ────────────────────────────────────────────────

# Example KSEB (Kerala) approximate slabs — for demonstration only
DEFAULT_SLABS = [
    {"up_to": 50,   "rate": 2.90},
    {"up_to": 100,  "rate": 3.50},
    {"up_to": 150,  "rate": 4.50},
    {"up_to": 200,  "rate": 5.80},
    {"up_to": 300,  "rate": 7.00},
    {"up_to": 500,  "rate": 7.50},
    {"up_to": float("inf"), "rate": 8.00},
]


def calculate_slab_bill(kwh: float, slabs: list[dict] | None = None,
                         fixed_charge: float = 50.0,
                         tax_pct: float = 0.0) -> dict:
    """
    Calculate electricity bill using progressive tariff slabs.

    Args:
        kwh: Consumption in kWh
        slabs: List of {"up_to": N, "rate": R} dicts (sorted ascending)
        fixed_charge: Fixed monthly charge in ₹
        tax_pct: Tax percentage (0–100)

    Returns:
        dict with full breakdown
    """
    if slabs is None:
        slabs = DEFAULT_SLABS

    if kwh < 0:
        raise ValueError("Consumption cannot be negative.")

    remaining = kwh
    prev_limit = 0
    slab_details = []
    energy_charge = 0.0

    for slab in slabs:
        if remaining <= 0:
            break
        limit = slab["up_to"]
        rate = slab["rate"]
        slab_units = min(remaining, limit - prev_limit)
        slab_cost = round(slab_units * rate, 2)
        slab_details.append({
            "range": f"{int(prev_limit)+1}–{int(limit) if limit != float('inf') else '∞'} units",
            "units": round(slab_units, 2),
            "rate": rate,
            "cost": slab_cost,
        })
        energy_charge += slab_cost
        remaining -= slab_units
        prev_limit = limit

    energy_charge = round(energy_charge, 2)
    subtotal = round(energy_charge + fixed_charge, 2)
    tax_amount = round(subtotal * tax_pct / 100, 2)
    total_bill = round(subtotal + tax_amount, 2)

    return {
        "consumption_kwh": round(kwh, 2),
        "slab_details": slab_details,
        "energy_charge": energy_charge,
        "fixed_charge": fixed_charge,
        "subtotal": subtotal,
        "tax_pct": tax_pct,
        "tax_amount": tax_amount,
        "total_bill": total_bill,
        "method": "Slab/Tiered Rate",
        "note": (
            "Slab rates shown are approximate and for demonstration only. "
            "Check your state electricity board's current tariff schedule."
        ),
    }


# ─── APPLIANCE ENERGY CALCULATION ────────────────────────────────────────────

def calculate_appliance_energy(power_watts: float, hours_per_day: float,
                                 quantity: int = 1, days: int = 30) -> dict:
    """
    Calculate energy consumed by an appliance.

    Formula: Energy (kWh) = Power (W) × Hours × Quantity × Days / 1000

    Args:
        power_watts: Rated power in watts
        hours_per_day: Average daily usage hours
        quantity: Number of identical appliances
        days: Number of days (default 30 for monthly)

    Returns:
        dict with energy and cost estimates
    """
    if power_watts <= 0:
        raise ValueError("Power rating must be greater than zero.")
    if hours_per_day < 0:
        raise ValueError("Usage hours cannot be negative.")
    if quantity < 1:
        raise ValueError("Quantity must be at least 1.")
    if days < 1:
        raise ValueError("Days must be at least 1.")

    daily_kwh = (power_watts * hours_per_day * quantity) / 1000
    monthly_kwh = round(daily_kwh * days, 3)
    daily_kwh = round(daily_kwh, 3)
    annual_kwh = round(daily_kwh * 365, 1)

    return {
        "power_watts": power_watts,
        "hours_per_day": hours_per_day,
        "quantity": quantity,
        "days": days,
        "daily_kwh": daily_kwh,
        "monthly_kwh": monthly_kwh,
        "annual_kwh": annual_kwh,
    }


def enrich_appliances_with_energy(df: pd.DataFrame, tariff: float = 6.5,
                                    days: int = 30) -> pd.DataFrame:
    """
    Add energy, cost, and contribution columns to an appliance DataFrame.

    Formula: Energy (kWh) = (Power in Watts × Quantity × Daily Usage Hours × Days Used) / 1000

    Args:
        df: DataFrame with columns: power_watts, hours_per_day, quantity, optional days_per_month
        tariff: ₹ per kWh
        days: Fallback number of days for calculation if days_per_month not present

    Returns:
        DataFrame with additional columns: daily_kwh, monthly_kwh, monthly_cost, pct_share, rank
    """
    if df.empty:
        return df

    df = df.copy()
    if "days_per_month" in df.columns:
        usage_days = df["days_per_month"].fillna(days)
    else:
        usage_days = days

    df["daily_kwh"] = (df["power_watts"] * df["hours_per_day"] * df["quantity"]) / 1000.0
    df["monthly_kwh"] = ((df["power_watts"] * df["hours_per_day"] * df["quantity"] * usage_days) / 1000.0).round(2)
    df["monthly_cost"] = (df["monthly_kwh"] * tariff).round(2)
    df["daily_kwh"] = df["daily_kwh"].round(3)

    total_kwh = df["monthly_kwh"].sum()
    if total_kwh > 0:
        df["pct_share"] = ((df["monthly_kwh"] / total_kwh) * 100).round(1)
    else:
        df["pct_share"] = 0.0

    df["rank"] = df["monthly_kwh"].rank(ascending=False, method="min").astype(int)

    return df
