# ⚡ WattWise — AI-Based Electricity Consumption Analyzer

**WattWise** is a browser-based electricity consumption analysis application built for an MDC (Minor Degree Course) college project. It combines consumption data management, interactive analytics, bill estimation, appliance auditing, forecasting, anomaly detection, and energy-saving recommendations in one Streamlit interface.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-red)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

---

## Overview

Households often receive electricity bills without understanding which appliances contribute most to consumption or how usage changes over time. WattWise helps users turn raw consumption records into understandable insights through:

- Manual and CSV-based consumption entry
- Historical analytics and interactive visualizations
- Flat-rate and progressive tariff bill estimation
- Next-month and seven-day consumption forecasts
- Statistical and machine-learning anomaly detection
- Appliance-level energy auditing and What-If savings simulations
- Local SQLite storage and CSV export

---

## Key Features

| Feature | Description |
|---|---|
| **Landing Page** | Project introduction and navigation into the application |
| **Dashboard** | KPIs, consumption trends, monthly totals, category distribution, and anomaly markers |
| **Consumption Analytics** | Date/year/category filters, moving averages, month-over-month changes, and seasonal summaries |
| **ML Forecasting** | Compares Ridge Regression, Random Forest Regressor, and a naive previous-observation baseline |
| **Anomaly Detection** | Rolling Z-score and Isolation Forest engines for high-usage and low-usage alerts |
| **Appliance Intelligence** | Physical energy calculation, Pareto-style ranking, CRUD operations, and What-If analysis |
| **Energy Recommendations** | Prioritized rule-based savings suggestions with estimated monthly and annual savings |
| **Bill Estimator** | Flat-rate and progressive slab-based bill calculations with tariff breakdowns |
| **Data Entry** | Validated manual entry, CSV upload, duplicate handling, and sample-template download |
| **Reports & Data** | View, edit, delete, export, summarize, and load/remove sample records |
| **Theme Support** | Light, dark, and system theme modes |

> 📘 See [`EVALUATION_GUIDE.md`](./EVALUATION_GUIDE.md) for formulas, methodology, demo workflow, and viva preparation.

---

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.10+ |
| User interface | Streamlit |
| Data processing | Pandas, NumPy |
| Machine learning | Scikit-learn — Ridge, Random Forest, Isolation Forest |
| Visualization | Plotly |
| Database | SQLite3 |
| Testing | unittest / pytest |
| Deployment | Render-compatible configuration |

Exact minimum dependency versions are defined in [`requirements.txt`](./requirements.txt).

---

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/maniksharma3767-arch/WattWise-AI.git
cd WattWise-AI
```

### 2. Create and activate a virtual environment

**Windows:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Run the app

```bash
streamlit run app.py
```

Open `http://localhost:8501` if it does not launch automatically.

---

## Loading Demo Data

1. Run the application.
2. Open **Reports & Data** from the sidebar.
3. Select the **Sample Data** tab.
4. Choose **Load Sample Data**.

The generator loads:

- 18 monthly consumption records
- 14 household appliance records
- Reproducible synthetic values marked with `is_sample = 1`

Use **Remove All Sample Data** on the same page to delete only demo records from both tables.

---

## Project Structure

```text
WattWise-AI/
├── app.py                         # Streamlit entry point and navigation
├── requirements.txt               # Python dependencies
├── README.md                      # Project documentation
├── EVALUATION_GUIDE.md            # Formulas and viva guide
├── LICENSE                        # MIT license
├── database.py                    # SQLite initialization and CRUD operations
├── data_processor.py              # CSV processing and KPI calculations
├── bill_calculator.py             # Flat-rate and slab tariff calculations
├── prediction_model.py            # Forecasting and model comparison
├── anomaly_detector.py            # Rolling Z-score and Isolation Forest detection
├── recommendations.py            # Rule-based energy-saving recommendations
├── sample_data.py                 # Reproducible demo data generator
├── views/
│   ├── landing_page.py
│   ├── dashboard.py
│   ├── analytics_page.py
│   ├── prediction.py
│   ├── anomaly_detection.py
│   ├── appliance_analyzer.py
│   ├── recommendations_page.py
│   ├── bill_estimator.py
│   ├── add_consumption.py
│   ├── reports.py
│   └── about.py
├── ui/
│   ├── components.py              # Reusable UI components
│   ├── icons.py
│   ├── theme.py
│   └── styles.css
├── data/
│   └── wattwise.db                # SQLite database, created automatically
├── frontend/                      # Additional frontend assets/code
└── tests/
    ├── test_modules.py
    └── test_advanced_components.py
```

---

## Architecture

```text
Browser
  │
  ▼
app.py — theme setup, navigation, and page routing
  │
  ├── views/ — Streamlit page renderers
  │
  ├── ui/ — shared components, icons, themes, and styles
  │
  └── Core modules
      ├── database.py
      ├── data_processor.py
      ├── bill_calculator.py
      ├── prediction_model.py
      ├── anomaly_detector.py
      ├── recommendations.py
      └── sample_data.py
              │
              ▼
       SQLite database
```

The database is initialized on application startup. By default, records persist locally in `data/wattwise.db`.

A custom SQLite path can be supplied with the `WATTWISE_DB_PATH` environment variable:

```bash
export WATTWISE_DB_PATH=/absolute/path/to/wattwise.db
```

On Windows PowerShell:

```powershell
$env:WATTWISE_DB_PATH="C:\data\wattwise.db"
```

---

## Forecasting Method

WattWise evaluates three approaches:

1. **Ridge Regression** — a regularized linear model
2. **Random Forest Regressor** — a nonlinear ensemble model
3. **Naive baseline** — the previous observation

The model uses cyclic month features, a sequential row index, previous-period consumption, and a three-period shifted rolling mean:

| Feature | Purpose |
|---|---|
| `month_sin`, `month_cos` | Capture recurring seasonal patterns |
| `row_index` | Represent long-term time progression |
| `lag_1` | Previous period's consumption |
| `rolling_mean_3` | Smoothed historical consumption |

Training behavior adapts to dataset size:

- Fewer than 3 records: forecasting is disabled
- 3–5 records: weighted moving-average fallback
- 6–9 records: model is trained, but no time holdout is used
- 10 or more records: first 80% is used for training and the final 20% for evaluation

Lag and rolling features are shifted by one period to reduce the risk of data leakage. Performance is reported using MAE, MSE, RMSE, and R². The app also generates a seven-day recursive forecast and estimates the next month's consumption.

---

## Anomaly Detection

WattWise combines two complementary engines:

- **Rolling Z-score:** detects unusually high or low values relative to nearby observations
- **Isolation Forest:** evaluates multiple consumption characteristics and identifies potentially isolated records

A record is considered unusual when detected by either engine. Detection requires at least three valid records; Isolation Forest training requires at least eight records.

Anomalies are indicators for investigation, not confirmation of a metering or electrical fault.

---

## Database Schema

### `consumption`

| Column | Type | Constraint |
|---|---|---|
| `id` | INTEGER | Primary key, autoincrement |
| `date` | TEXT | Not null |
| `month` | TEXT | Not null; `YYYY-MM` |
| `kwh` | REAL | Greater than or equal to 0 |
| `tariff` | REAL | Greater than 0 |
| `category` | TEXT | Defaults to `General` |
| `notes` | TEXT | Optional |
| `is_sample` | INTEGER | 1 for demo data |
| `created_at` | TEXT | SQLite timestamp |

### `appliances`

| Column | Type | Constraint |
|---|---|---|
| `id` | INTEGER | Primary key, autoincrement |
| `name` | TEXT | Not null |
| `power_watts` | REAL | Greater than 0 |
| `quantity` | INTEGER | Default: 1 |
| `hours_per_day` | REAL | Greater than or equal to 0 |
| `days_per_month` | INTEGER | 1–31, default: 30 |
| `category` | TEXT | Defaults to `General` |
| `notes` | TEXT | Optional |
| `is_sample` | INTEGER | 1 for demo data |
| `created_at` | TEXT | SQLite timestamp |

Monthly appliance energy is calculated as:

```text
kWh/month = watts × quantity × hours/day × days/month ÷ 1000
```

---

## Running Tests

Run the main test suite:

```bash
python tests/test_modules.py
```

Or, if pytest is installed:

```bash
python -m pytest tests/test_modules.py tests/test_advanced_components.py -v
```

Coverage includes bill calculations, appliance energy calculations, CSV validation, database CRUD operations, forecasting fallbacks and edge cases, anomaly detection, KPIs, period changes, and sample-data reproducibility.

---

## Limitations

- Forecast quality depends on the quantity and quality of available observations.
- Bill estimates may omit fixed charges, fuel adjustments, GST, subsidies, taxes, and utility-specific rules.
- Anomaly detection is statistical and is not a real-time electrical fault diagnostic system.
- The application does not currently connect to smart-meter or utility APIs.
- SQLite and local deployment are best suited to individual or demonstration use.
- Monthly records provide lower granularity than hourly or daily smart-meter data.

---

## Future Enhancements

- [ ] Daily and hourly consumption tracking
- [ ] Smart-meter and utility API integration
- [ ] Email/SMS anomaly and high-usage alerts
- [ ] Multi-user authentication and cloud persistence
- [ ] Solar generation and grid-offset calculations
- [ ] PDF report export
- [ ] Region-specific tariff configuration
- [ ] Anonymous neighborhood usage comparisons

---

## License

This project is licensed under the **MIT License**. See [`LICENSE`](./LICENSE) for details.

The repository was developed as an educational MDC (Minor Degree Course) college project.

---

## Acknowledgements

- [Streamlit](https://streamlit.io/) — interactive application framework
- [Scikit-learn](https://scikit-learn.org/) — forecasting and anomaly models
- [Plotly](https://plotly.com/) — interactive visualizations
- [Pandas](https://pandas.pydata.org/) — tabular data processing
- [NumPy](https://numpy.org/) — numerical operations

---

*⚡ WattWise — Making electricity data accessible and actionable.*
