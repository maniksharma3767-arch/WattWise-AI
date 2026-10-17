"""
tests/test_modules.py — WattWise Automated Test Suite
Tests core functionality: bill calculation, appliance energy, CSV validation,
database operations, prediction, and anomaly detection.

Run with:  python -m pytest tests/test_modules.py -v
       or:  python tests/test_modules.py
"""

import sys
import os
import unittest
import tempfile
import sqlite3

# Add parent directory so we can import wattwise modules
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pandas as pd
import numpy as np


# ══════════════════════════════════════════════════════════════════════════════
# 1. Bill Calculation Tests
# ══════════════════════════════════════════════════════════════════════════════
class TestBillCalculator(unittest.TestCase):

    def setUp(self):
        from bill_calculator import calculate_simple_bill, calculate_slab_bill
        self.simple = calculate_simple_bill
        self.slab = calculate_slab_bill

    def test_simple_bill_basic(self):
        result = self.simple(300, 6.50)
        self.assertAlmostEqual(result["total_bill"], 1950.0, places=2)
        self.assertEqual(result["consumption_kwh"], 300)
        self.assertEqual(result["method"], "Flat Rate")

    def test_simple_bill_zero_kwh(self):
        result = self.simple(0, 6.50)
        self.assertEqual(result["total_bill"], 0.0)

    def test_simple_bill_negative_kwh(self):
        with self.assertRaises(ValueError):
            self.simple(-10, 6.50)

    def test_simple_bill_zero_tariff(self):
        with self.assertRaises(ValueError):
            self.simple(100, 0)

    def test_simple_bill_negative_tariff(self):
        with self.assertRaises(ValueError):
            self.simple(100, -5)

    def test_simple_bill_decimal(self):
        result = self.simple(150.5, 7.25)
        expected = round(150.5 * 7.25, 2)
        self.assertAlmostEqual(result["total_bill"], expected, places=2)

    def test_slab_bill_low_consumption(self):
        """0–50 units should only hit the first slab."""
        result = self.slab(40, fixed_charge=0, tax_pct=0)
        self.assertGreater(result["total_bill"], 0)
        self.assertEqual(len(result["slab_details"]), 1)

    def test_slab_bill_with_fixed_charge(self):
        result = self.slab(100, fixed_charge=50, tax_pct=0)
        self.assertGreater(result["total_bill"], result["energy_charge"])
        self.assertEqual(result["fixed_charge"], 50)

    def test_slab_bill_with_tax(self):
        result = self.slab(200, fixed_charge=50, tax_pct=10)
        self.assertAlmostEqual(
            result["total_bill"],
            round(result["subtotal"] * 1.1, 2),
            places=1
        )

    def test_slab_bill_negative_kwh(self):
        with self.assertRaises(ValueError):
            self.slab(-100)


# ══════════════════════════════════════════════════════════════════════════════
# 2. Appliance Energy Calculation Tests
# ══════════════════════════════════════════════════════════════════════════════
class TestApplianceEnergy(unittest.TestCase):

    def setUp(self):
        from bill_calculator import calculate_appliance_energy, enrich_appliances_with_energy
        self.calc = calculate_appliance_energy
        self.enrich = enrich_appliances_with_energy

    def test_basic_calculation(self):
        """1000W × 4hrs × 1 unit × 30 days / 1000 = 120 kWh/month"""
        result = self.calc(1000, 4, quantity=1, days=30)
        self.assertAlmostEqual(result["monthly_kwh"], 120.0, places=2)
        self.assertAlmostEqual(result["daily_kwh"], 4.0, places=3)

    def test_multiple_quantity(self):
        """75W fan × 3 fans × 8hrs / 1000 = 1.8 kWh/day"""
        result = self.calc(75, 8, quantity=3, days=1)
        self.assertAlmostEqual(result["monthly_kwh"], 1.8, places=2)

    def test_zero_hours(self):
        """Appliance not used — should return 0 kWh."""
        result = self.calc(1000, 0, quantity=1, days=30)
        self.assertEqual(result["monthly_kwh"], 0.0)

    def test_invalid_power(self):
        with self.assertRaises(ValueError):
            self.calc(0, 4)

    def test_negative_hours(self):
        with self.assertRaises(ValueError):
            self.calc(1000, -2)

    def test_enrich_dataframe(self):
        df = pd.DataFrame([
            {"name": "Fan", "power_watts": 75, "quantity": 2, "hours_per_day": 10},
            {"name": "AC", "power_watts": 1500, "quantity": 1, "hours_per_day": 8},
        ])
        enriched = self.enrich(df, tariff=6.5, days=30)
        self.assertIn("monthly_kwh", enriched.columns)
        self.assertIn("monthly_cost", enriched.columns)
        self.assertGreater(enriched["monthly_kwh"].sum(), 0)
        # AC should consume more than fan
        ac_kwh = enriched[enriched["name"] == "AC"]["monthly_kwh"].values[0]
        fan_kwh = enriched[enriched["name"] == "Fan"]["monthly_kwh"].values[0]
        self.assertGreater(ac_kwh, fan_kwh)

    def test_enrich_empty_dataframe(self):
        df = pd.DataFrame()
        result = self.enrich(df)
        self.assertTrue(result.empty)


# ══════════════════════════════════════════════════════════════════════════════
# 3. CSV Validation Tests
# ══════════════════════════════════════════════════════════════════════════════
class TestCSVValidation(unittest.TestCase):

    def setUp(self):
        from data_processor import validate_csv
        self.validate = validate_csv

    def _make_csv(self, content: str) -> bytes:
        return content.encode("utf-8")

    def test_valid_csv(self):
        csv = self._make_csv("date,kwh,tariff\n2024-01-15,300,6.5\n2024-02-15,280,6.5\n")
        df, errors = self.validate(csv)
        self.assertIsNotNone(df)
        self.assertEqual(len(df), 2)

    def test_missing_required_column(self):
        csv = self._make_csv("date,kwh\n2024-01-15,300\n")
        df, errors = self.validate(csv)
        self.assertIsNone(df)
        self.assertTrue(any("tariff" in e.lower() or "missing" in e.lower() for e in errors))

    def test_invalid_date(self):
        csv = self._make_csv("date,kwh,tariff\nnot-a-date,300,6.5\n")
        df, errors = self.validate(csv)
        # Row should be dropped
        self.assertTrue(df is None or df.empty)

    def test_negative_kwh(self):
        csv = self._make_csv("date,kwh,tariff\n2024-01-15,-50,6.5\n")
        df, errors = self.validate(csv)
        # Negative kWh rows should be removed
        if df is not None and not df.empty:
            self.assertTrue((df["kwh"] >= 0).all())
        else:
            self.assertTrue(len(errors) > 0)

    def test_zero_tariff_row_dropped(self):
        csv = self._make_csv("date,kwh,tariff\n2024-01-15,300,0\n2024-02-15,280,6.5\n")
        df, errors = self.validate(csv)
        if df is not None:
            self.assertTrue((df["tariff"] > 0).all())

    def test_duplicate_dates(self):
        csv = self._make_csv(
            "date,kwh,tariff\n2024-01-15,300,6.5\n2024-01-15,280,6.5\n"
        )
        df, errors = self.validate(csv)
        # Should keep only first of duplicates
        if df is not None:
            self.assertEqual(len(df), 1)

    def test_empty_csv(self):
        csv = self._make_csv("date,kwh,tariff\n")
        df, errors = self.validate(csv)
        self.assertTrue(df is None or (df is not None and df.empty))

    def test_optional_columns_filled(self):
        csv = self._make_csv("date,kwh,tariff\n2024-01-15,300,6.5\n")
        df, errors = self.validate(csv)
        self.assertIsNotNone(df)
        self.assertIn("category", df.columns)
        self.assertIn("notes", df.columns)

    def test_malformed_csv(self):
        csv = b"\xff\xfe not valid csv content \x00\x01"
        df, errors = self.validate(csv)
        # Should either return an error or None
        self.assertTrue(df is None or len(errors) > 0)


# ══════════════════════════════════════════════════════════════════════════════
# 4. Database Tests (uses a temporary DB file)
# ══════════════════════════════════════════════════════════════════════════════
class TestDatabase(unittest.TestCase):

    def setUp(self):
        """Use a temporary database for each test."""
        self.tmp_dir = tempfile.mkdtemp()
        self.tmp_db = os.path.join(self.tmp_dir, "test_wattwise.db")
        # Monkey-patch the DB path for isolation
        import database as db_module
        self.db = db_module
        self._original_path = db_module.DB_PATH
        db_module.DB_PATH = self.tmp_db
        db_module.initialize_database()

    def tearDown(self):
        import database as db_module
        db_module.DB_PATH = self._original_path
        try:
            os.remove(self.tmp_db)
            os.rmdir(self.tmp_dir)
        except Exception:
            pass

    def test_insert_and_retrieve(self):
        ok = self.db.insert_consumption("2024-01-15", 300.0, 6.5, "Residential", "Test")
        self.assertTrue(ok)
        df = self.db.get_all_consumption()
        self.assertEqual(len(df), 1)
        self.assertAlmostEqual(df.iloc[0]["kwh"], 300.0)

    def test_insert_multiple_records(self):
        for i in range(5):
            self.db.insert_consumption(f"2024-{i+1:02d}-15", 200 + i * 10, 6.5)
        df = self.db.get_all_consumption()
        self.assertEqual(len(df), 5)

    def test_update_record(self):
        self.db.insert_consumption("2024-01-15", 300.0, 6.5)
        df = self.db.get_all_consumption()
        record_id = int(df.iloc[0]["id"])
        ok = self.db.update_consumption(record_id, "2024-01-15", 350.0, 7.0, "Commercial", "Updated")
        self.assertTrue(ok)
        df2 = self.db.get_all_consumption()
        self.assertAlmostEqual(df2.iloc[0]["kwh"], 350.0)

    def test_delete_record(self):
        self.db.insert_consumption("2024-01-15", 300.0, 6.5)
        df = self.db.get_all_consumption()
        record_id = int(df.iloc[0]["id"])
        ok = self.db.delete_consumption(record_id)
        self.assertTrue(ok)
        df2 = self.db.get_all_consumption()
        self.assertTrue(df2.empty)

    def test_sample_data_flag(self):
        self.db.insert_consumption("2024-01-15", 300.0, 6.5, is_sample=1)
        self.db.insert_consumption("2024-02-15", 280.0, 6.5, is_sample=0)
        self.assertTrue(self.db.has_sample_data())

    def test_delete_sample_data_only(self):
        self.db.insert_consumption("2024-01-15", 300.0, 6.5, is_sample=1)
        self.db.insert_consumption("2024-02-15", 280.0, 6.5, is_sample=0)
        self.db.delete_all_sample_data()
        df = self.db.get_all_consumption()
        # Only the non-sample record should remain
        self.assertEqual(len(df), 1)
        self.assertEqual(int(df.iloc[0]["is_sample"]), 0)

    def test_bulk_insert(self):
        records = [
            {"date": "2024-01-15", "kwh": 300, "tariff": 6.5, "category": "Residential", "notes": ""},
            {"date": "2024-02-15", "kwh": 280, "tariff": 6.5, "category": "Residential", "notes": ""},
        ]
        success, failure = self.db.bulk_insert_consumption(records)
        self.assertEqual(success, 2)
        self.assertEqual(failure, 0)

    def test_monthly_summary(self):
        self.db.insert_consumption("2024-01-10", 100, 6.5)
        self.db.insert_consumption("2024-01-20", 150, 6.5)
        self.db.insert_consumption("2024-02-15", 200, 6.5)
        summary = self.db.get_monthly_summary()
        self.assertEqual(len(summary), 2)
        jan = summary[summary["month"] == "2024-01"]
        self.assertAlmostEqual(jan["total_kwh"].values[0], 250.0)

    def test_empty_database_returns_empty_df(self):
        df = self.db.get_all_consumption()
        self.assertTrue(df.empty)


# ══════════════════════════════════════════════════════════════════════════════
# 5. Prediction Model Tests
# ══════════════════════════════════════════════════════════════════════════════
class TestPredictionModel(unittest.TestCase):

    def setUp(self):
        from prediction_model import get_prediction, MIN_RECORDS_FOR_PREDICTION
        self.predict = get_prediction
        self.min_records = MIN_RECORDS_FOR_PREDICTION

    def _make_df(self, n: int, start="2023-01-15") -> pd.DataFrame:
        """Create n monthly consumption records."""
        dates = pd.date_range(start=start, periods=n, freq="MS")
        dates = [d.replace(day=15) for d in dates]
        kwh_values = [200 + 50 * np.sin(i * np.pi / 6) + np.random.normal(0, 10)
                      for i in range(n)]
        return pd.DataFrame({
            "date": [d.strftime("%Y-%m-%d") for d in dates],
            "kwh": [max(50, k) for k in kwh_values],
            "tariff": [6.5] * n,
        })

    def test_insufficient_data_empty(self):
        result = self.predict(pd.DataFrame())
        self.assertEqual(result["status"], "insufficient_data")
        self.assertIsNone(result["predicted_kwh"])

    def test_insufficient_data_1_record(self):
        df = self._make_df(1)
        result = self.predict(df)
        self.assertEqual(result["status"], "insufficient_data")

    def test_fallback_with_3_records(self):
        df = self._make_df(3)
        result = self.predict(df)
        self.assertIn(result["status"], ["fallback", "ok"])
        # Even fallback should return a positive prediction
        if result["predicted_kwh"] is not None:
            self.assertGreater(result["predicted_kwh"], 0)

    def test_ml_prediction_with_enough_data(self):
        np.random.seed(42)
        df = self._make_df(self.min_records)
        result = self.predict(df)
        self.assertIn(result["status"], ["ok", "fallback"])
        self.assertIsNotNone(result["predicted_kwh"])
        self.assertGreater(result["predicted_kwh"], 0)

    def test_prediction_never_negative(self):
        """Predicted value should always be ≥ 0."""
        np.random.seed(42)
        df = self._make_df(12)
        result = self.predict(df)
        if result["predicted_kwh"] is not None:
            self.assertGreaterEqual(result["predicted_kwh"], 0)

    def test_prediction_with_18_months(self):
        np.random.seed(42)
        df = self._make_df(18)
        result = self.predict(df)
        self.assertEqual(result["status"], "ok")
        self.assertIsNotNone(result["predicted_kwh"])
        # With enough data, MAE should be computed
        self.assertIsNotNone(result["mae"])

    def test_next_period_is_string(self):
        np.random.seed(42)
        df = self._make_df(8)
        result = self.predict(df)
        self.assertIsInstance(result["next_period"], str)
        self.assertNotEqual(result["next_period"], "N/A")


# ══════════════════════════════════════════════════════════════════════════════
# 6. Anomaly Detection Tests
# ══════════════════════════════════════════════════════════════════════════════
class TestAnomalyDetection(unittest.TestCase):

    def setUp(self):
        from anomaly_detector import detect_anomalies
        self.detect = detect_anomalies

    def _make_df(self, kwh_list: list) -> pd.DataFrame:
        dates = pd.date_range("2024-01-01", periods=len(kwh_list), freq="ME")
        return pd.DataFrame({
            "date": [d.strftime("%Y-%m-%d") for d in dates],
            "kwh": kwh_list,
        })

    def test_empty_dataframe(self):
        result = self.detect(pd.DataFrame())
        self.assertEqual(result["status"], "insufficient_data")

    def test_too_few_records(self):
        df = self._make_df([200, 210])
        result = self.detect(df)
        self.assertEqual(result["status"], "insufficient_data")

    def test_no_anomaly_in_uniform_data(self):
        df = self._make_df([200, 205, 198, 202, 201, 199, 203])
        result = self.detect(df)
        self.assertEqual(result["status"], "ok")
        self.assertTrue(result["anomalies"].empty)

    def test_clear_anomaly_detected(self):
        """Spike to 5× normal should definitely be flagged."""
        normal = [200] * 8
        normal[4] = 1200  # Obvious spike
        df = self._make_df(normal)
        result = self.detect(df)
        self.assertEqual(result["status"], "ok")
        self.assertFalse(result["anomalies"].empty)

    def test_anomaly_has_required_columns(self):
        normal = [200] * 8
        normal[3] = 1000
        df = self._make_df(normal)
        result = self.detect(df)
        if not result["anomalies"].empty:
            for col in ["date", "kwh", "z_score", "reason"]:
                self.assertIn(col, result["anomalies"].columns)

    def test_stats_computed(self):
        df = self._make_df([200, 210, 195, 205, 200, 198])
        result = self.detect(df)
        self.assertIn("global_mean", result["stats"])
        self.assertGreater(result["stats"]["global_mean"], 0)

    def test_identical_values_no_crash(self):
        """All identical values → std=0, should not crash."""
        df = self._make_df([200, 200, 200, 200, 200])
        try:
            result = self.detect(df)
            self.assertIn(result["status"], ["ok", "insufficient_data"])
        except Exception as e:
            self.fail(f"detect_anomalies crashed with identical values: {e}")


# ══════════════════════════════════════════════════════════════════════════════
# 7. KPI and Data Processor Tests
# ══════════════════════════════════════════════════════════════════════════════
class TestDataProcessor(unittest.TestCase):

    def setUp(self):
        from data_processor import compute_kpi, compute_period_change
        self.kpi = compute_kpi
        self.period_change = compute_period_change

    def _make_df(self, records: list) -> pd.DataFrame:
        return pd.DataFrame(records)

    def test_kpi_empty_dataframe(self):
        result = self.kpi(pd.DataFrame())
        self.assertEqual(result["total_kwh"], 0.0)
        self.assertEqual(result["record_count"], 0)

    def test_kpi_basic(self):
        df = self._make_df([
            {"date": "2024-01-15", "kwh": 300, "tariff": 6.5},
            {"date": "2024-02-15", "kwh": 250, "tariff": 6.5},
        ])
        result = self.kpi(df)
        self.assertAlmostEqual(result["total_kwh"], 550.0)
        self.assertAlmostEqual(result["total_bill"], 3575.0)
        self.assertEqual(result["record_count"], 2)

    def test_period_change_not_enough_months(self):
        df = self._make_df([{"date": "2024-01-15", "kwh": 300, "tariff": 6.5}])
        change = self.period_change(df)
        self.assertEqual(change, 0.0)

    def test_period_change_increase(self):
        df = self._make_df([
            {"date": "2024-01-15", "kwh": 200, "tariff": 6.5},
            {"date": "2024-02-15", "kwh": 300, "tariff": 6.5},
        ])
        change = self.period_change(df)
        self.assertAlmostEqual(change, 50.0, places=0)  # 50% increase

    def test_period_change_decrease(self):
        df = self._make_df([
            {"date": "2024-01-15", "kwh": 300, "tariff": 6.5},
            {"date": "2024-02-15", "kwh": 150, "tariff": 6.5},
        ])
        change = self.period_change(df)
        self.assertAlmostEqual(change, -50.0, places=0)  # 50% decrease


# ══════════════════════════════════════════════════════════════════════════════
# 8. Sample Data Tests
# ══════════════════════════════════════════════════════════════════════════════
class TestSampleData(unittest.TestCase):

    def test_generates_correct_count(self):
        from sample_data import generate_sample_consumption
        records = generate_sample_consumption(n_months=12)
        self.assertEqual(len(records), 12)

    def test_all_records_have_required_fields(self):
        from sample_data import generate_sample_consumption
        records = generate_sample_consumption(n_months=5)
        for r in records:
            self.assertIn("date", r)
            self.assertIn("kwh", r)
            self.assertIn("tariff", r)
            self.assertGreater(r["kwh"], 0)
            self.assertGreater(r["tariff"], 0)

    def test_reproducible_output(self):
        """Same seed should produce same data every time."""
        from sample_data import generate_sample_consumption
        r1 = generate_sample_consumption(n_months=6)
        r2 = generate_sample_consumption(n_months=6)
        for rec1, rec2 in zip(r1, r2):
            self.assertEqual(rec1["date"], rec2["date"])
            self.assertAlmostEqual(rec1["kwh"], rec2["kwh"], places=5)

    def test_appliance_records(self):
        from sample_data import generate_sample_appliances
        appliances = generate_sample_appliances()
        self.assertGreater(len(appliances), 0)
        for a in appliances:
            self.assertIn("name", a)
            self.assertIn("power_watts", a)
            self.assertGreater(a["power_watts"], 0)


# ══════════════════════════════════════════════════════════════════════════════
# Runner
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("=" * 70)
    print("  WattWise — Automated Test Suite")
    print("=" * 70)
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestBillCalculator))
    suite.addTests(loader.loadTestsFromTestCase(TestApplianceEnergy))
    suite.addTests(loader.loadTestsFromTestCase(TestCSVValidation))
    suite.addTests(loader.loadTestsFromTestCase(TestDatabase))
    suite.addTests(loader.loadTestsFromTestCase(TestPredictionModel))
    suite.addTests(loader.loadTestsFromTestCase(TestAnomalyDetection))
    suite.addTests(loader.loadTestsFromTestCase(TestDataProcessor))
    suite.addTests(loader.loadTestsFromTestCase(TestSampleData))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
