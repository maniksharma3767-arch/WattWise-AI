"""
recommendations.py — WattWise Energy Optimization & Recommendation Engine
Rule-based intelligence engine analyzing historical consumption, appliance loads,
anomaly events, and user tariff to generate transparent, actionable energy savings.
"""

from __future__ import annotations

import pandas as pd
import numpy as np
from bill_calculator import enrich_appliances_with_energy


def generate_recommendations(
    consumption_df: pd.DataFrame | None = None,
    appliance_df: pd.DataFrame | None = None,
    tariff: float = 6.50,
    anomalies_df: pd.DataFrame | None = None,
) -> list[dict]:
    """
    Generate prioritized, formula-driven energy optimization recommendations.

    Each recommendation dict contains:
      - title: Short heading
      - description: Detailed explanation with context
      - priority: 'High' | 'Medium' | 'Low'
      - category: 'Appliance' | 'Behavioral' | 'Efficiency' | 'Target' | 'Anomaly'
      - current_kwh: float (current monthly consumption)
      - suggested_kwh: float (target consumption)
      - units_saved: float (kWh saved per month)
      - monthly_savings_inr: float (₹ saved per month)
      - annual_savings_inr: float (₹ saved per year)
      - formula: Mathematical explanation of the calculation
      - assumption: Stated assumptions behind the estimate
      - potential_saving: User-friendly string
      - basis: Data source triggering the rule
    """
    recs: list[dict] = []

    # ── 1. APPLIANCE-LEVEL OPTIMIZATION RULES ────────────────────────────────
    if appliance_df is not None and not appliance_df.empty:
        enriched = enrich_appliances_with_energy(appliance_df, tariff=tariff)
        total_appliance_kwh = float(enriched["monthly_kwh"].sum())

        # Rule 1A: High Consumption Appliance Hours Reduction
        # Identify top consuming appliances (>40 kWh/month)
        heavy_consumers = enriched[enriched["monthly_kwh"] >= 30.0].sort_values("monthly_kwh", ascending=False)
        for _, app in heavy_consumers.head(3).iterrows():
            name = app["name"]
            watts = float(app["power_watts"])
            hrs = float(app["hours_per_day"])
            qty = int(app["quantity"])
            days = int(app.get("days_per_month", 30))
            current_kwh = float(app["monthly_kwh"])

            if hrs >= 2.0:
                reduction_hrs = 1.5 if hrs >= 6.0 else 1.0
                suggested_hrs = max(0.5, hrs - reduction_hrs)
                suggested_kwh = round((watts * suggested_hrs * qty * days) / 1000.0, 2)
                units_saved = round(current_kwh - suggested_kwh, 2)
                monthly_inr = round(units_saved * tariff, 2)
                annual_inr = round(monthly_inr * 12, 2)

                recs.append({
                    "title": f"Optimize Usage Hours: {name}",
                    "description": (
                        f"Your {name} runs {hrs:.1f} hrs/day and accounts for {current_kwh:.1f} kWh/month "
                        f"({app.get('pct_share', 0):.1f}% of appliance consumption). "
                        f"Trimming daily operation by {reduction_hrs:.1f} hour(s) will lower its footprint."
                    ),
                    "priority": "High" if current_kwh >= 80.0 else "Medium",
                    "category": "Appliance",
                    "current_kwh": current_kwh,
                    "suggested_kwh": suggested_kwh,
                    "units_saved": units_saved,
                    "monthly_savings_inr": monthly_inr,
                    "annual_savings_inr": annual_inr,
                    "formula": f"Saved kWh = ({watts:.0f}W × {reduction_hrs:.1f} hrs × {qty} unit(s) × {days} days) / 1000 = {units_saved} kWh",
                    "assumption": f"Assumes {reduction_hrs:.1f} hr/day reduction at flat tariff of ₹{tariff:.2f}/kWh across {days} days.",
                    "potential_saving": f"~₹{monthly_inr:,.0f}/month (₹{annual_inr:,.0f}/year)",
                    "basis": f"Appliance audit: {name} ({watts:.0f}W, {hrs:.1f} hrs/day)",
                })

        # Rule 1B: Air Conditioning Optimization
        ac_mask = enriched["name"].str.contains("ac|air conditioner|air-con|hvac", case=False, na=False)
        ac_apps = enriched[ac_mask]
        if not ac_apps.empty:
            ac_kwh = float(ac_apps["monthly_kwh"].sum())
            # Bureau of Energy Efficiency (BEE): each 1°C increase saves ~6% energy. Moving from 20°C to 24°C saves ~24%
            savings_pct = 0.20
            units_saved = round(ac_kwh * savings_pct, 2)
            suggested_kwh = round(ac_kwh - units_saved, 2)
            monthly_inr = round(units_saved * tariff, 2)
            annual_inr = round(monthly_inr * 12, 2)

            recs.append({
                "title": "Optimize Air Conditioning Thermostat (Set to 24°C)",
                "description": (
                    f"Cooling equipment consumes approximately {ac_kwh:.1f} kWh/month. "
                    "According to BEE guidelines, raising thermostat from 18–20°C to an optimal 24°C "
                    "reduces compressor workload by approximately 20% without compromising comfort."
                ),
                "priority": "High",
                "category": "Efficiency",
                "current_kwh": ac_kwh,
                "suggested_kwh": suggested_kwh,
                "units_saved": units_saved,
                "monthly_savings_inr": monthly_inr,
                "annual_savings_inr": annual_inr,
                "formula": f"Saved kWh = {ac_kwh:.1f} kWh × 20% thermostat efficiency gain = {units_saved} kWh",
                "assumption": "Based on BEE study: ~6% energy savings per degree Celsius increase in setpoint.",
                "potential_saving": f"~₹{monthly_inr:,.0f}/month (₹{annual_inr:,.0f}/year)",
                "basis": f"Active cooling appliances: {', '.join(ac_apps['name'].tolist())}",
            })

        # Rule 1C: Water Heater (Geyser) Timer Optimization
        geyser_mask = enriched["name"].str.contains("geyser|water heater|boiler", case=False, na=False)
        geyser_apps = enriched[geyser_mask]
        if not geyser_apps.empty:
            geyser_kwh = float(geyser_apps["monthly_kwh"].sum())
            units_saved = round(geyser_kwh * 0.25, 2)
            suggested_kwh = round(geyser_kwh - units_saved, 2)
            monthly_inr = round(units_saved * tariff, 2)
            annual_inr = round(monthly_inr * 12, 2)

            recs.append({
                "title": "Geyser Duty Cycle & Standby Heat Loss Mitigation",
                "description": (
                    f"Water heating consumes {geyser_kwh:.1f} kWh/month. Leaving geysers powered on "
                    "causes cyclic reheating (standing losses). Installing a 15-minute timer or switching off "
                    "immediately after heating saves roughly 25% energy."
                ),
                "priority": "Medium",
                "category": "Appliance",
                "current_kwh": geyser_kwh,
                "suggested_kwh": suggested_kwh,
                "units_saved": units_saved,
                "monthly_savings_inr": monthly_inr,
                "annual_savings_inr": annual_inr,
                "formula": f"Saved kWh = {geyser_kwh:.1f} kWh × 25% standby loss reduction = {units_saved} kWh",
                "assumption": "Standard 25% standing water heating loss prevention at ₹{tariff:.2f}/kWh.",
                "potential_saving": f"~₹{monthly_inr:,.0f}/month (₹{annual_inr:,.0f}/year)",
                "basis": "Water heating appliance identified in inventory.",
            })

    # ── 2. HISTORICAL CONSUMPTION & TREND RULES ──────────────────────────────
    if consumption_df is not None and not consumption_df.empty:
        cdf = consumption_df.copy()
        cdf["date"] = pd.to_datetime(cdf["date"])
        cdf = cdf.sort_values("date").reset_index(drop=True)
        n = len(cdf)
        avg_kwh = float(cdf["kwh"].mean())
        latest_kwh = float(cdf["kwh"].iloc[-1])

        # Rule 2A: Recent Consumption Surge Warning
        if n >= 3:
            recent_avg = float(cdf["kwh"].tail(3).mean())
            older_avg = float(cdf["kwh"].head(max(1, n - 3)).mean())
            if recent_avg > older_avg * 1.15:
                increase_kwh = round(recent_avg - older_avg, 2)
                monthly_inr = round(increase_kwh * tariff, 2)
                annual_inr = round(monthly_inr * 12, 2)

                recs.append({
                    "title": "Reverse Recent Consumption Surge",
                    "description": (
                        f"Recent consumption has averaged {recent_avg:.1f} kWh, which is "
                        f"{((recent_avg / older_avg - 1) * 100):.1f}% higher than earlier baseline ({older_avg:.1f} kWh). "
                        "Reverting to your historical baseline will avoid unnecessary billing tier escalation."
                    ),
                    "priority": "High",
                    "category": "Behavioral",
                    "current_kwh": recent_avg,
                    "suggested_kwh": older_avg,
                    "units_saved": increase_kwh,
                    "monthly_savings_inr": monthly_inr,
                    "annual_savings_inr": annual_inr,
                    "formula": f"Saved kWh = {recent_avg:.1f} kWh (recent avg) - {older_avg:.1f} kWh (baseline) = {increase_kwh} kWh",
                    "assumption": f"Restoring baseline usage pattern with ₹{tariff:.2f}/kWh tariff.",
                    "potential_saving": f"~₹{monthly_inr:,.0f}/month (₹{annual_inr:,.0f}/year)",
                    "basis": f"Trend divergence: Last 3 periods ({recent_avg:.1f} kWh) vs Baseline ({older_avg:.1f} kWh)",
                })

        # Rule 2B: 10% Household Conservation Target
        target_pct = 0.10
        target_saved = round(latest_kwh * target_pct, 2)
        suggested_target_kwh = round(latest_kwh * (1.0 - target_pct), 2)
        monthly_target_inr = round(target_saved * tariff, 2)
        annual_target_inr = round(monthly_target_inr * 12, 2)

        recs.append({
            "title": "10% Efficiency Milestone Target",
            "description": (
                f"Setting a realistic 10% monthly reduction goal on your latest bill ({latest_kwh:.1f} kWh) "
                f"targets a consumption level of {suggested_target_kwh:.1f} kWh. "
                "Achievable through combined appliance scheduling and standby power cutoff."
            ),
            "priority": "Medium",
            "category": "Target",
            "current_kwh": latest_kwh,
            "suggested_kwh": suggested_target_kwh,
            "units_saved": target_saved,
            "monthly_savings_inr": monthly_target_inr,
            "annual_savings_inr": annual_target_inr,
            "formula": f"Saved kWh = {latest_kwh:.1f} kWh × 10% target = {target_saved} kWh",
            "assumption": "Feasible 10% household conservation goal.",
            "potential_saving": f"~₹{monthly_target_inr:,.0f}/month (₹{annual_target_inr:,.0f}/year)",
            "basis": f"Latest monthly consumption ({latest_kwh:.1f} kWh)",
        })

    # ── 3. ANOMALY DETECTION INTEGRATION RULES ────────────────────────────────
    if anomalies_df is not None and not anomalies_df.empty:
        high_anomalies = anomalies_df[anomalies_df.get("alert_type", "") == "High Usage"]
        if not high_anomalies.empty:
            worst_kwh = float(high_anomalies["kwh"].max())
            date_str = str(high_anomalies.iloc[-1].get("date", "recent period"))
            # Estimated excess above normal
            excess_kwh = round(worst_kwh * 0.30, 2)
            suggested_kwh = round(worst_kwh - excess_kwh, 2)
            monthly_inr = round(excess_kwh * tariff, 2)
            annual_inr = round(monthly_inr * 12, 2)

            recs.append({
                "title": "Investigate High Consumption Anomaly Event",
                "description": (
                    f"An unusual usage spike reaching {worst_kwh:.1f} kWh was detected on {date_str}. "
                    "Inspect whether heavy machinery, malfunctioning compressor coils, or temporary electric heaters "
                    "were operated during this timeframe."
                ),
                "priority": "High",
                "category": "Anomaly",
                "current_kwh": worst_kwh,
                "suggested_kwh": suggested_kwh,
                "units_saved": excess_kwh,
                "monthly_savings_inr": monthly_inr,
                "annual_savings_inr": annual_inr,
                "formula": f"Prevented excess kWh = {worst_kwh:.1f} kWh × 30% anomaly excess = {excess_kwh} kWh",
                "assumption": "Preventing recurring unmonitored anomaly spikes.",
                "potential_saving": f"~₹{monthly_inr:,.0f} per avoided spike event",
                "basis": f"Dual Anomaly Detection flagged {len(high_anomalies)} high-usage event(s)",
            })

    # ── 4. BASELINE BEST PRACTICES (Always Applicable) ────────────────────────
    # Standby / Phantom Load Elimination
    standby_kwh = 15.0  # Approx 15-20 kWh/month phantom load for typical homes
    standby_monthly_inr = round(standby_kwh * tariff, 2)
    standby_annual_inr = round(standby_monthly_inr * 12, 2)
    recs.append({
        "title": "Eliminate Vampire / Standby Power Loads",
        "description": (
            "Smart TVs, chargers, set-top boxes, and microwave clocks draw 5–15W continuously even when off. "
            "Plugging entertainment and workstation gear into master switch power strips completely cuts this waste."
        ),
        "priority": "Low",
        "category": "Efficiency",
        "current_kwh": standby_kwh,
        "suggested_kwh": 0.0,
        "units_saved": standby_kwh,
        "monthly_savings_inr": standby_monthly_inr,
        "annual_savings_inr": standby_annual_inr,
        "formula": f"Saved kWh = ~20W average phantom draw × 24 hrs × 30 days / 1000 = {standby_kwh:.1f} kWh",
        "assumption": "Average household phantom standby consumption across idle electronics.",
        "potential_saving": f"~₹{standby_monthly_inr:,.0f}/month (₹{standby_annual_inr:,.0f}/year)",
        "basis": "Standard household phantom load audit benchmark",
    })

    # Sort strictly by priority: High (0) → Medium (1) → Low (2), then by monthly savings descending
    priority_order = {"High": 0, "Medium": 1, "Low": 2}
    recs.sort(key=lambda x: (priority_order.get(x["priority"], 3), -x["monthly_savings_inr"]))

    return recs
