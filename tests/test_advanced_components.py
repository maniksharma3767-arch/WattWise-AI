"""
tests/test_advanced_components.py — Comprehensive Validation Test Suite
Validates all 5 advanced technical components for the WattWise MDC College Evaluation:
1. Linear Regression and Random Forest Forecasting + Evaluation Metrics
2. Statistical and Isolation Forest Anomaly Detection
3. Comprehensive Consumption Analytics (Pandas and NumPy)
4. Appliance Energy Calculations & Full CRUD
5. Rule-Based Energy Optimization Engine & Mathematical Savings Calculations
"""

import unittest
import pandas as pd
import numpy as np
import tempfile
import os
import shutil

import database as db
import sample_data as sd
from prediction_model import evaluate_and_compare_models, train_and_predict, get_prediction, MIN_RECORDS_FOR_PREDICTION
from anomaly_detector import detect_anomalies
from data_processor import compute_advanced_analytics, compute_kpi
from bill_calculator import calculate_appliance_energy, enrich_appliances_with_energy, calculate_simple_bill
from recommendations import generate_recommendations


class TestMachineLearningForecasting(unittest.TestCase):
    """Component 1: ML Consumption Forecasting Validation"""

    def setUp(self):
        # 18 months synthetic test data
        self.sample_records = sd.generate_sample_consumption(18)
        self.df = pd.DataFrame(self.sample_records)
        self.df["date"] = pd.to_datetime(self.df["date"])

    def test_evaluate_and_compare_models(self):
        result = evaluate_and_compare_models(self.df)
        self.assertEqual(result["status"], "ok")
        self.assertIn(result["best_model"], ["Linear Regression", "Random Forest Regressor"])

        # Check metrics existence
        comp_df = result["comparison_table"]
        self.assertEqual(len(comp_df), 3)  # LR, RF, Naive Baseline
        for col in ["Model", "mae", "mse", "rmse", "r2"]:
            self.assertIn(col, comp_df.columns)

        # Check non-negative errors
        for metric in ["mae", "mse", "rmse"]:
            self.assertGreaterEqual(result["lr_metrics"][metric], 0.0)
            self.assertGreaterEqual(result["rf_metrics"][metric], 0.0)

        # Check multi-horizon forecasts
        next_month = result["forecast_next_month"]
        self.assertGreater(next_month["best"], 0.0)
        self.assertIn("period", next_month)

        # 7-day forecast
        seven_days = result["forecast_7days"]
        self.assertEqual(len(seven_days), 7)
        self.assertTrue((seven_days["predicted_kwh"] >= 0).all())

    def test_train_and_predict_backwards_compatible(self):
        res = train_and_predict(self.df)
        self.assertEqual(res["status"], "ok")
        self.assertIsNotNone(res["predicted_kwh"])
        self.assertGreater(res["predicted_kwh"], 0.0)
        self.assertIn("mae", res)
        self.assertIn("rmse", res)
        self.assertIn("r2", res)

    def test_insufficient_data_handling(self):
        # Less than 6 records
        small_df = self.df.head(4).copy()
        res = get_prediction(small_df)
        # Should fallback gracefully to weighted moving average or report limitation
        self.assertIn(res["status"], ["fallback", "insufficient_data"])

        # 1 record only
        tiny_df = self.df.head(1).copy()
        res_tiny = get_prediction(tiny_df)
        self.assertEqual(res_tiny["status"], "insufficient_data")
        self.assertIsNone(res_tiny["predicted_kwh"])

        # Same single date repeated 6 times should report insufficient date diversity
        same_date_df = pd.DataFrame({
            "date": ["2026-12-01"] * 6,
            "kwh": [100.0] * 6,
            "tariff": [6.5] * 6,
        })
        res_same = evaluate_and_compare_models(same_date_df)
        self.assertEqual(res_same["status"], "insufficient_data")

    def test_dec_to_jan_small_irregular_dataset_no_zero_collapse(self):
        # Regression test for 7 records spanning Oct-Dec predicting January cleanly (> 0 kWh)
        df_irr = pd.DataFrame([
            {"date": "2026-10-17", "kwh": 250.0, "tariff": 6.50},
            {"date": "2026-10-20", "kwh": 250.0, "tariff": 6.50},
            {"date": "2026-11-24", "kwh": 250.0, "tariff": 6.50},
            {"date": "2026-11-24", "kwh": 250.0, "tariff": 6.50},
            {"date": "2026-11-24", "kwh": 13.0, "tariff": 2.25},
            {"date": "2026-12-02", "kwh": 250.0, "tariff": 6.50},
            {"date": "2026-12-02", "kwh": 50.0, "tariff": 3.00},
        ])
        res = evaluate_and_compare_models(df_irr)
        self.assertEqual(res["status"], "ok")
        nm = res["forecast_next_month"]
        self.assertEqual(nm["period"], "January 2027")
        self.assertGreater(nm["linear_regression"], 0.0)
        self.assertGreater(nm["random_forest"], 0.0)
        self.assertGreater(nm["best"], 0.0)
        self.assertGreater(nm["estimated_cost"], 0.0)
        self.assertIsNone(res["accuracy_pct"])  # No hold-out split for < 10 valid rows
        self.assertTrue((res["forecast_7days"]["predicted_kwh"] > 0.0).all())
        self.assertTrue((res["forecast_7days"]["estimated_cost"] > 0.0).all())


class TestAnomalyDetection(unittest.TestCase):
    """Component 2: Dual-Engine Anomaly Detection Validation"""

    def setUp(self):
        self.sample_records = sd.generate_sample_consumption(24)
        self.df = pd.DataFrame(self.sample_records)
        self.df["date"] = pd.to_datetime(self.df["date"])

    def test_statistical_and_isolation_forest_detection(self):
        result = detect_anomalies(self.df, method="combined")
        self.assertEqual(result["status"], "ok")

        counts = result["counts"]
        self.assertIn("total_anomalies", counts)
        self.assertIn("high_alerts", counts)
        self.assertIn("low_alerts", counts)
        self.assertIn("method_agreement", counts)

        # Ensure explainability string exists for all anomalies
        anomalies = result["anomalies"]
        if not anomalies.empty:
            for _, r in anomalies.iterrows():
                self.assertIn(r["alert_type"], ["High Usage", "Low Usage"])
                self.assertTrue(len(r["reason"]) > 10)

        # Full dataframe checks
        full_df = result["full_df"]
        self.assertIn("z_score", full_df.columns)
        self.assertIn("anomaly_score", full_df.columns)
        self.assertIn("threshold_high", full_df.columns)

    def test_insufficient_data_anomaly(self):
        tiny_df = self.df.head(2).copy()
        res = detect_anomalies(tiny_df)
        self.assertEqual(res["status"], "insufficient_data")
        self.assertTrue(res["anomalies"].empty)

    def test_anomaly_sensitivity_threshold(self):
        # Higher threshold should yield equal or fewer anomalies
        strict_res = detect_anomalies(self.df, z_threshold_high=2.8, z_threshold_low=-2.8)
        sensitive_res = detect_anomalies(self.df, z_threshold_high=1.2, z_threshold_low=-1.2)
        self.assertLessEqual(strict_res["counts"]["total_anomalies"], sensitive_res["counts"]["total_anomalies"])
        self.assertIn("peak_spike_kwh", strict_res["counts"])

    def test_anomaly_defensive_handling(self):
        # Missing columns
        bad_df = pd.DataFrame({"random_col": [1, 2, 3]})
        res = detect_anomalies(bad_df)
        self.assertEqual(res["status"], "missing_columns")

        # Dirty data with strings and NaNs
        dirty_df = pd.DataFrame({
            "date": ["2026-01-01", "2026-01-02", "invalid_date", "2026-01-04", "2026-01-05"],
            "kwh": [10.0, "bad_num", 15.0, 12.0, 95.0]
        })
        res_dirty = detect_anomalies(dirty_df)
        # Drops invalid rows (remaining: 3 valid rows), executes cleanly
        self.assertIn(res_dirty["status"], ["ok", "insufficient_data"])


class TestConsumptionAnalytics(unittest.TestCase):
    """Component 3: Pandas & NumPy Analytics Validation"""

    def setUp(self):
        records = sd.generate_sample_consumption(18)
        self.df = pd.DataFrame(records)
        self.df["date"] = pd.to_datetime(self.df["date"])

    def test_compute_advanced_analytics(self):
        analytics = compute_advanced_analytics(self.df)
        summary = analytics["summary"]

        self.assertGreater(summary["total_kwh"], 0.0)
        self.assertGreater(summary["avg_daily_kwh"], 0.0)
        self.assertGreater(summary["avg_monthly_kwh"], 0.0)
        self.assertGreaterEqual(summary["max_kwh"], summary["min_kwh"])
        self.assertGreater(summary["record_count"], 0)

        # MoM table checks
        mom_df = analytics["mom_df"]
        self.assertFalse(mom_df.empty)
        self.assertIn("mom_pct_change", mom_df.columns)
        self.assertIn("mom_change_kwh", mom_df.columns)

        # Seasonal table checks
        seasonal_df = analytics["seasonal_df"]
        self.assertFalse(seasonal_df.empty)
        self.assertIn("season", seasonal_df.columns)
        self.assertAlmostEqual(seasonal_df["share_pct"].sum(), 100.0, delta=1.0)

        # Peak periods
        peaks = analytics["peak_periods"]
        self.assertLessEqual(len(peaks), 5)
        self.assertGreater(len(peaks), 0)


class TestApplianceCalculationsAndCRUD(unittest.TestCase):
    """Component 4: Appliance Energy Calculations & Database CRUD"""

    def setUp(self):
        # Create temp sqlite database for test isolation
        self.temp_dir = tempfile.mkdtemp()
        self.orig_db_path = db.DB_PATH
        db.DB_PATH = os.path.join(self.temp_dir, "test_wattwise.db")
        db.initialize_database()

    def tearDown(self):
        db.DB_PATH = self.orig_db_path
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_energy_formula_calculation(self):
        # Energy (kWh) = (Watts * Quantity * Hours * Days) / 1000
        # 1000W * 2 units * 5 hours * 30 days / 1000 = 300 kWh
        res = calculate_appliance_energy(power_watts=1000, hours_per_day=5, quantity=2, days=30)
        self.assertEqual(res["daily_kwh"], 10.0)
        self.assertEqual(res["monthly_kwh"], 300.0)

    def test_enrich_with_days_per_month(self):
        df = pd.DataFrame([
            {"name": "Washing Machine", "power_watts": 800, "hours_per_day": 2.0, "quantity": 1, "days_per_month": 15},
            {"name": "Refrigerator", "power_watts": 150, "hours_per_day": 24.0, "quantity": 1, "days_per_month": 30},
        ])
        enriched = enrich_appliances_with_energy(df, tariff=6.0)
        # Washing machine: 800 * 2 * 1 * 15 / 1000 = 24 kWh
        # Refrigerator: 150 * 24 * 1 * 30 / 1000 = 108 kWh
        wm = enriched[enriched["name"] == "Washing Machine"].iloc[0]
        fridge = enriched[enriched["name"] == "Refrigerator"].iloc[0]

        self.assertAlmostEqual(wm["monthly_kwh"], 24.0, places=1)
        self.assertAlmostEqual(fridge["monthly_kwh"], 108.0, places=1)
        self.assertEqual(fridge["rank"], 1)
        self.assertEqual(wm["rank"], 2)

    def test_appliance_full_crud(self):
        # Insert
        ok = db.insert_appliance(
            name="Smart Inverter AC",
            power_watts=1200.0,
            quantity=1,
            hours_per_day=8.0,
            days_per_month=30,
            category="Cooling",
            notes="Living room",
            is_sample=0,
        )
        self.assertTrue(ok)

        # Read
        apps = db.get_all_appliances()
        self.assertEqual(len(apps), 1)
        app_id = int(apps.iloc[0]["id"])
        self.assertEqual(apps.iloc[0]["name"], "Smart Inverter AC")
        self.assertEqual(int(apps.iloc[0]["days_per_month"]), 30)

        # Update (Edit)
        update_ok = db.update_appliance(
            record_id=app_id,
            name="Smart Inverter AC (Upgraded)",
            power_watts=1000.0,
            quantity=1,
            hours_per_day=6.0,
            days_per_month=28,
            category="Cooling",
            notes="Eco mode enabled",
        )
        self.assertTrue(update_ok)

        updated_apps = db.get_all_appliances()
        self.assertEqual(updated_apps.iloc[0]["name"], "Smart Inverter AC (Upgraded)")
        self.assertEqual(updated_apps.iloc[0]["power_watts"], 1000.0)

        # Delete
        del_ok = db.delete_appliance(app_id)
        self.assertTrue(del_ok)
        self.assertTrue(db.get_all_appliances().empty)


class TestRecommendationOptimizationEngine(unittest.TestCase):
    """Component 5: Rule-Based Energy Optimization Engine Validation"""

    def setUp(self):
        self.consumption_df = pd.DataFrame(sd.generate_sample_consumption(18))
        self.appliance_df = pd.DataFrame(sd.generate_sample_appliances())

    def test_generate_recommendations(self):
        recs = generate_recommendations(
            consumption_df=self.consumption_df,
            appliance_df=self.appliance_df,
            tariff=7.0,
        )
        self.assertGreater(len(recs), 0)

        for r in recs:
            # Check mandatory mathematical audit attributes
            self.assertIn(r["priority"], ["High", "Medium", "Low"])
            self.assertIn("current_kwh", r)
            self.assertIn("suggested_kwh", r)
            self.assertIn("units_saved", r)
            self.assertIn("monthly_savings_inr", r)
            self.assertIn("annual_savings_inr", r)
            self.assertIn("formula", r)
            self.assertIn("assumption", r)

            # Saved amount should be positive or zero
            self.assertGreaterEqual(r["units_saved"], 0.0)
            self.assertGreaterEqual(r["monthly_savings_inr"], 0.0)
            self.assertAlmostEqual(r["annual_savings_inr"], r["monthly_savings_inr"] * 12, delta=0.5)


if __name__ == "__main__":
    unittest.main()
