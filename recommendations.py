"""
recommendations.py — WattWise Energy-Saving Recommendations
Generates rule-based, data-driven energy-saving tips.
"""

import pandas as pd
import numpy as np
from bill_calculator import enrich_appliances_with_energy


def generate_recommendations(consumption_df: pd.DataFrame,
                               appliance_df: pd.DataFrame | None = None,
                               tariff: float = 6.5) -> list[dict]:
    """
    Generate personalized energy-saving recommendations.

    Each recommendation is a dict with:
      - title (str): Short heading
      - description (str): Detailed explanation
      - potential_saving (str): Estimated saving in ₹ or %
      - priority (str): 'High' | 'Medium' | 'Low'
      - icon (str): Emoji icon for UI display
      - basis (str): What data triggered this recommendation

    Args:
        consumption_df: Historical consumption records
        appliance_df: Appliance records (optional)
        tariff: ₹ per kWh (for cost estimates)
    """
    recs = []

    # ── Consumption-based recommendations ────────────────────────────────────
    if consumption_df is not None and not consumption_df.empty:
        df = consumption_df.copy()
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date").reset_index(drop=True)

        n = len(df)
        avg_kwh = df["kwh"].mean()
        max_kwh = df["kwh"].max()
        recent_kwh = df["kwh"].iloc[-1] if n > 0 else 0

        # Check recent trend
        if n >= 3:
            recent_avg = df["kwh"].tail(3).mean()
            older_avg = df["kwh"].head(max(1, n - 3)).mean()

            if recent_avg > older_avg * 1.15:
                increase_pct = round((recent_avg - older_avg) / older_avg * 100, 1)
                monthly_extra_cost = round((recent_avg - older_avg) * tariff, 0)
                recs.append({
                    "title": "📈 Rising Consumption Trend Detected",
                    "description": (
                        f"Your recent average consumption ({recent_avg:.1f} kWh) is "
                        f"{increase_pct}% higher than your earlier average ({older_avg:.1f} kWh). "
                        "Check for newly added appliances, seasonal changes, or behavioral shifts."
                    ),
                    "potential_saving": f"~₹{monthly_extra_cost:.0f}/month if reduced to previous level",
                    "priority": "High",
                    "icon": "⚡",
                    "basis": f"Last 3 records vs earlier records",
                })

        # Peak consumption alert
        if recent_kwh > avg_kwh * 1.2:
            recs.append({
                "title": "🔴 Latest Period: Above-Average Consumption",
                "description": (
                    f"Your most recent consumption ({recent_kwh:.1f} kWh) is "
                    f"{round((recent_kwh/avg_kwh - 1)*100, 1)}% above your average "
                    f"({avg_kwh:.1f} kWh). Identify high-usage appliances and monitor usage."
                ),
                "potential_saving": f"~₹{round((recent_kwh - avg_kwh)*tariff, 0):.0f} if brought to average",
                "priority": "High",
                "icon": "🔌",
                "basis": "Latest record vs historical average",
            })

        # High seasonal consumption
        if n >= 6:
            df["month_num"] = df["date"].dt.month
            monthly_avg = df.groupby("month_num")["kwh"].mean()
            peak_month = monthly_avg.idxmax()
            peak_val = monthly_avg.max()
            low_val = monthly_avg.min()
            if peak_val > low_val * 1.3:
                month_names = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
                               7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}
                recs.append({
                    "title": f"🌡️ Seasonal Peak in {month_names.get(peak_month, str(peak_month))}",
                    "description": (
                        f"Consumption peaks in {month_names.get(peak_month, str(peak_month))} "
                        f"({peak_val:.1f} kWh avg), likely due to air conditioning or heating. "
                        "Set your AC/heater thermostat to optimal temperatures (24–26°C for AC)."
                    ),
                    "potential_saving": f"~₹{round((peak_val - low_val)*tariff, 0):.0f}/month in peak vs off-peak",
                    "priority": "Medium",
                    "icon": "❄️",
                    "basis": "Monthly consumption pattern analysis",
                })

        # General tip if consumption is high overall
        if avg_kwh > 300:
            recs.append({
                "title": "💡 High Average Consumption",
                "description": (
                    f"Your average consumption is {avg_kwh:.1f} kWh, which is relatively high. "
                    "Consider switching to LED lighting, energy-efficient appliances (5-star rated), "
                    "and solar water heaters to reduce consumption significantly."
                ),
                "potential_saving": "10–20% reduction possible",
                "priority": "Medium",
                "icon": "🌱",
                "basis": f"Average kWh across {n} records",
            })
        elif avg_kwh > 150:
            recs.append({
                "title": "✅ Moderate Consumption — Room for Improvement",
                "description": (
                    f"Your average of {avg_kwh:.1f} kWh is moderate. "
                    "Unplugging idle devices (vampire power), using power strips, "
                    "and scheduling heavy appliances during off-peak hours can help."
                ),
                "potential_saving": "5–10% reduction possible",
                "priority": "Low",
                "icon": "🔋",
                "basis": f"Average kWh across {n} records",
            })
        else:
            recs.append({
                "title": "🎉 Below-Average Consumption — Great Job!",
                "description": (
                    f"Your average consumption ({avg_kwh:.1f} kWh) is quite low. "
                    "Keep it up by continuing energy-conscious habits. "
                    "Consider renewable energy (rooftop solar) for further savings."
                ),
                "potential_saving": "Maintain current habits",
                "priority": "Low",
                "icon": "☀️",
                "basis": f"Average kWh across {n} records",
            })

    # ── Appliance-based recommendations ──────────────────────────────────────
    if appliance_df is not None and not appliance_df.empty:
        enriched = enrich_appliances_with_energy(appliance_df, tariff=tariff)

        # Find top energy-consuming appliances
        if not enriched.empty:
            top = enriched.nlargest(3, "monthly_kwh")
            for _, row in top.iterrows():
                if row["monthly_kwh"] > 30:  # Only recommend for significant consumers
                    saving_1hr = round(row["daily_kwh"] / row["hours_per_day"] * tariff * 30, 0) if row["hours_per_day"] > 0 else 0
                    recs.append({
                        "title": f"🔌 High Usage: {row['name']}",
                        "description": (
                            f"Your {row['name']} consumes {row['monthly_kwh']:.1f} kWh/month "
                            f"(₹{row['monthly_cost']:.0f}/month). "
                            f"Running it {row['hours_per_day']:.1f} hrs/day × {row['quantity']} unit(s). "
                            "Consider reducing usage by 1 hour/day or upgrading to a more efficient model."
                        ),
                        "potential_saving": f"~₹{saving_1hr:.0f}/month by reducing 1 hr/day",
                        "priority": "High" if row["monthly_kwh"] > 100 else "Medium",
                        "icon": "⚠️",
                        "basis": f"Appliance: {row['name']} — {row['power_watts']}W",
                    })

        # Air conditioning specific tip
        ac_rows = enriched[enriched["name"].str.lower().str.contains(
            "ac|air con|air-con|aircondition", na=False
        )]
        if not ac_rows.empty:
            recs.append({
                "title": "❄️ Air Conditioner Optimization Tip",
                "description": (
                    "Set AC temperature to 24°C instead of 18–20°C. "
                    "Each 1°C increase in AC setpoint saves approximately 6% energy. "
                    "Use fan mode for mild weather and clean filters monthly."
                ),
                "potential_saving": "Up to 20% reduction in AC costs",
                "priority": "High",
                "icon": "🌬️",
                "basis": "AC appliance detected in your list",
            })

    # ── Always-applicable tips ────────────────────────────────────────────────
    recs.append({
        "title": "💡 Switch to LED Lighting",
        "description": (
            "LED bulbs use 75–80% less energy than incandescent bulbs and last 25× longer. "
            "Replacing 10 conventional bulbs with LEDs can save 300–500 kWh/year."
        ),
        "potential_saving": "~₹1,950–₹3,250/year (at ₹6.50/kWh)",
        "priority": "Medium",
        "icon": "💡",
        "basis": "General best practice",
    })

    recs.append({
        "title": "🔌 Eliminate Standby Power (Phantom Load)",
        "description": (
            "TVs, chargers, set-top boxes, and microwaves draw power even when 'off'. "
            "Use smart power strips or switch off at the socket to eliminate standby consumption."
        ),
        "potential_saving": "5–10% of total monthly bill",
        "priority": "Low",
        "icon": "🔋",
        "basis": "General best practice",
    })

    recs.append({
        "title": "☀️ Use Natural Light and Ventilation",
        "description": (
            "Open curtains and windows during the day to reduce lighting needs. "
            "Use ceiling fans instead of AC for mild weather — fans use 50–75W vs 1,500W for AC."
        ),
        "potential_saving": "₹300–₹600/month in summer",
        "priority": "Low",
        "icon": "🌞",
        "basis": "General best practice",
    })

    # Sort by priority: High → Medium → Low
    priority_order = {"High": 0, "Medium": 1, "Low": 2}
    recs.sort(key=lambda x: priority_order.get(x["priority"], 3))

    return recs
