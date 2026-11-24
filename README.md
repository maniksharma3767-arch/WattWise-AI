# ⚡ WattWise — AI-Based Electricity Consumption Analyzer

> **MDC (Minor Degree Course) College Project**  
> Built with Python · Streamlit · Scikit-learn · Plotly · SQLite

---

## Project Overview

**WattWise** is a web-based electricity consumption analysis tool that helps households understand and optimize their electricity usage. It allows users to enter consumption data manually or via CSV upload, visualize patterns with interactive charts, estimate electricity bills, predict future consumption using machine learning, detect unusual usage periods, and receive personalized energy-saving recommendations — all without requiring physical smart meters or external API services.

---

## Problem Statement

Many households in India receive monthly electricity bills without understanding which appliances drive their consumption or how usage varies seasonally. This lack of visibility makes it difficult to reduce energy waste or plan for rising tariffs. WattWise addresses this gap by providing accessible data entry, visual analytics, and ML-based forecasting in a simple browser-based interface.

---

## Objectives

1. Enable manual entry and CSV upload of electricity consumption data with robust validation
2. Perform comprehensive time-series analytics (moving averages, MoM percentage changes, seasonal patterns) using Pandas and NumPy
3. Estimate electricity bills using configurable flat and progressive slab-based tariff rates
4. Predict future consumption using Scikit-Learn Machine Learning (Linear Regression & Random Forest Regressor compared with Naive Baseline)
5. Detect unusual consumption patterns using a dual-engine approach (Statistical Rolling Z-Score + Unsupervised Isolation Forest)
6. Deliver appliance-level energy auditing with full CRUD and an interactive "What-If" efficiency savings simulator
7. Generate prioritized rule-based energy optimization recommendations backed by transparent mathematical formulas
8. Provide a complete data management interface with CSV export capabilities and local SQLite persistence

---

## Features

| # | Feature | Description |
|---|---------|-------------|
| A | **Dashboard** | KPI cards (total kWh, bill, avg, prediction), trend chart, anomaly markers, monthly bar chart, category pie chart |
| B | **Consumption Analytics** | Dynamic time-series analytics, date/year/category filters, moving averages (3-period, 7-period), MoM change, seasonal distribution |
| C | **ML Forecasting** | Linear Regression & Random Forest Regressor on time-ordered split, evaluation metrics (MAE, MSE, RMSE, R²), Naive Baseline comparison, 7-day and next-month forecasts |
| D | **Anomaly Detection** | Dual engine: Statistical Rolling Z-score + Scikit-Learn Isolation Forest, high-spike and low-dip alerts, diagnostic root-cause explainability |
| E | **Appliance Intelligence** | Physical energy calculation ($W \times Q \times H \times D / 1000$), Pareto ranking, full CRUD (Add/Edit/Delete), and interactive "What-If" savings simulator |
| F | **Energy Optimization** | Prioritized rule-based strategies (High, Medium, Low) with explicit formulas, current vs suggested usage, monthly and annual ₹ savings |
| G | **Bill Estimator** | Simple flat-rate and progressive slab-based bill calculation with detailed breakdown |
| H | **Add Consumption** | Manual entry form with validation + CSV upload with error handling + sample template download |
| I | **Reports & Data** | View/edit/delete records, monthly summary, CSV export, sample data management |
| J | **About** | Project documentation, methodology, database design, file guide |

> 📘 **Full College Evaluation Guide & Viva Preparation:** See [`EVALUATION_GUIDE.md`](./EVALUATION_GUIDE.md) for complete mathematical formulations, actual experimental results, live demo workflow, and top 15 viva voce questions.

---

## Technology Stack

| Component | Library / Tool | Version |
|-----------|---------------|---------|
| Language | Python | 3.14 |
| Web Framework | Streamlit | 1.56+ |
| Data Processing | Pandas | 3.0+ |
| Numerical | NumPy | 2.4+ |
| Machine Learning | Scikit-learn | 1.8+ |
| Visualization | Plotly | 6.7+ |
| Database | SQLite3 (Python built-in) | — |
| Testing | unittest (Python built-in) | — |

---

## Architecture & Data Flow

```
User (Browser)
     ↕ HTTP (localhost:8501)
┌─────────────────────────────────┐
│         app.py (Entry Point)     │
│   Sidebar navigation + routing   │
└──────────────┬──────────────────┘
               │
    ┌──────────┴──────────┐
    │      pages/         │
    │  dashboard.py       │
    │  add_consumption.py │
    │  bill_estimator.py  │
    │  appliance_analyzer │
    │  prediction.py      │
    │  anomaly_detection  │
    │  recommendations    │
    │  reports.py         │
    │  about.py           │
    └──────────┬──────────┘
               │
    ┌──────────┴──────────────────┐
    │      Core Modules           │
    │  database.py                │
    │  data_processor.py          │
    │  bill_calculator.py         │
    │  prediction_model.py        │
    │  anomaly_detector.py        │
    │  recommendations.py         │
    │  sample_data.py             │
    └──────────┬──────────────────┘
               │
    ┌──────────┴──────────┐
    │  SQLite Database    │
    │  data/wattwise.db   │
    └─────────────────────┘
```

---

## Machine Learning Methodology

### Model: Ridge Regression (`sklearn.linear_model.Ridge`)

**Why Ridge Regression?**
- Appropriate for small datasets (handles ≥6 records)
- L2 regularization prevents overfitting
- Interpretable and fast to train
- Handles correlated features (lag + rolling mean) gracefully

### Feature Engineering

| Feature | Description | Captures |
|---------|-------------|---------|
| `month_num` | Month of year (1–12) | Seasonal patterns |
| `year` | Calendar year | Long-term trend |
| `row_index` | Sequential position | Time trend proxy |
| `lag_1` | Previous record's kWh | Autocorrelation |
| `rolling_mean_3` | 3-period rolling avg | Smoothed signal |

### Training Strategy

- **≥ 12 records:** Time-aware split (80% train / 20% test), MAE computed
- **6–11 records:** Train on all data, no evaluation split  
- **3–5 records:** Weighted moving average fallback  
- **< 3 records:** Prediction disabled with clear message

**No data leakage:** All lag features are computed using `shift(1)` so no future information reaches the model.

### Anomaly Detection: Rolling Z-Score

```
Z = (current_kWh - rolling_mean) / rolling_std
Flag: Z > 2.0 standard deviations above rolling average
```

Uses a rolling window (default size = 5) for context-aware comparison.

---

## Database Design

**Database:** SQLite file at `data/wattwise.db`

### Table: `consumption`
| Column | Type | Constraint | Description |
|--------|------|-----------|-------------|
| id | INTEGER | PK, AUTOINCREMENT | Unique record ID |
| date | TEXT | NOT NULL | YYYY-MM-DD |
| month | TEXT | NOT NULL | YYYY-MM (for aggregation) |
| kwh | REAL | CHECK ≥ 0 | Consumption in kWh |
| tariff | REAL | CHECK > 0 | ₹ per kWh |
| category | TEXT | DEFAULT 'General' | Usage category |
| notes | TEXT | — | Optional notes |
| is_sample | INTEGER | DEFAULT 0 | 1 = demo data |
| created_at | TEXT | DEFAULT now | Timestamp |

### Table: `appliances`
| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| name | TEXT | Appliance name |
| power_watts | REAL | Rated power (W) |
| quantity | INTEGER | Number of units |
| hours_per_day | REAL | Daily usage hours |
| category | TEXT | Category |
| notes | TEXT | Optional notes |
| is_sample | INTEGER | 1 = demo data |
| created_at | TEXT | Timestamp |

---

## Project Structure

```
wattwise/
├── app.py                    ← Main Streamlit app (entry point)
├── requirements.txt          ← Python dependencies
├── README.md                 ← This file
├── database.py               ← SQLite CRUD operations
├── data_processor.py         ← CSV validation, KPI calculations
├── bill_calculator.py        ← Bill estimation formulas
├── prediction_model.py       ← Ridge Regression ML model
├── anomaly_detector.py       ← Rolling Z-score anomaly detection
├── recommendations.py        ← Rule-based energy-saving tips
├── sample_data.py            ← Synthetic demo data generator
├── views/
│   ├── dashboard.py          ← Home dashboard page
│   ├── add_consumption.py    ← Data entry + CSV upload page
│   ├── bill_estimator.py     ← Bill calculation page
│   ├── appliance_analyzer.py ← Appliance energy breakdown page
│   ├── prediction.py         ← ML prediction page
│   ├── anomaly_detection.py  ← Anomaly detection page
│   ├── recommendations_page.py ← Energy tips page
│   ├── reports.py            ← Data management page
│   └── about.py              ← Project info page
├── assets/                   ← Static assets (logos, images)
├── data/                     ← SQLite database file (auto-created)
└── tests/
    └── test_modules.py       ← Automated test suite
```

---

## Installation & Setup

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Step 1: Navigate to the project folder
```bash
cd wattwise
```

### Step 2: Install dependencies
```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install streamlit pandas numpy scikit-learn plotly
```

### Step 3: Run the application
```bash
streamlit run app.py
```

The app will open automatically at **http://localhost:8501**

---

## Loading Sample Data

For a quick demo with pre-populated data:

1. Open the app in your browser
2. Go to **Reports & Data** in the sidebar
3. Click the **Sample Data** tab
4. Click **Load Sample Data**

This loads **18 months** of synthetic consumption records and **14 common household appliances** — all clearly labeled as demo data.

To remove sample data: click **Remove All Sample Data** on the same page.

---

## Running Tests

```bash
# Run all tests with verbose output
python tests/test_modules.py

# Or using pytest (if installed)
python -m pytest tests/test_modules.py -v
```

The test suite covers:
- Bill calculation (flat rate and slab-based)
- Appliance energy calculation
- CSV validation (valid, invalid, missing columns, duplicates)
- Database CRUD operations (insert, update, delete, bulk)
- ML prediction (empty data, insufficient data, sufficient data, no negative predictions)
- Anomaly detection (empty data, uniform data, clear spikes)
- KPI computation and period change calculation
- Sample data generation (count, fields, reproducibility)

---

## Limitations

1. **Prediction accuracy** depends on data quantity and quality — best with 12+ monthly records
2. **Bill estimates** exclude fixed charges, fuel surcharges, GST, and state subsidies
3. **Anomaly detection** is statistical — not a diagnostic tool for electrical faults
4. **No real-time integration** — all data must be entered manually or via CSV
5. **Single-user** — the SQLite database is local; not designed for multiple simultaneous users
6. **Monthly granularity** — finer (daily/hourly) tracking requires more frequent data entry

---

## Future Enhancements

- [ ] Daily/hourly consumption tracking
- [ ] Smart meter API integration (e.g., KSEB, MSEDCL portals)
- [ ] Email/SMS alerts for high consumption
- [ ] Multi-user support with authentication
- [ ] Solar energy offset calculations
- [ ] Export reports as PDF
- [ ] State-specific tariff slab configurations
- [ ] Comparison with neighborhood averages

---

## License

This project is developed for educational purposes as an MDC (Minor Degree Course) project. Feel free to use and modify it for learning.

---

## Acknowledgements

- [Streamlit](https://streamlit.io/) — for the excellent web framework
- [Scikit-learn](https://scikit-learn.org/) — for ML tools
- [Plotly](https://plotly.com/) — for interactive charts
- [Pandas](https://pandas.pydata.org/) — for data manipulation

---

*⚡ WattWise — Making electricity data accessible to everyone.*
