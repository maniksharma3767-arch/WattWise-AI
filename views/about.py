"""
pages/about.py — WattWise About Page
Project overview, methodology, and team information.
"""

import streamlit as st


def render_about():
    st.markdown("""
    <div style='background: linear-gradient(90deg, #1a6b3c 0%, #2e8b57 100%);
         padding: 1.5rem 1.5rem; border-radius: 12px; margin-bottom: 1.5rem; text-align:center;'>
        <h1 style='color:white; margin:0; font-size:2.5rem;'>⚡ WattWise</h1>
        <p style='color:#c8f0d8; margin:0.3rem 0 0; font-size:1.1rem;'>
            AI-Based Electricity Consumption Analyzer
        </p>
        <p style='color:#a8ddb5; margin:0.2rem 0 0; font-size:0.85rem;'>
            Minor Degree Course (MDC) Project · Python · Streamlit · Machine Learning
        </p>
    </div>
    """, unsafe_allow_html=True)

    tab_overview, tab_tech, tab_ml, tab_db, tab_files = st.tabs([
        "📖 Overview", "🛠️ Technology", "🤖 ML Methodology", "🗄️ Database", "📁 File Guide"
    ])

    with tab_overview:
        col1, col2 = st.columns([3, 2])
        with col1:
            st.markdown("""
            ## 🎯 Project Objective

            **WattWise** is a web-based electricity consumption analysis tool built as a
            Minor Degree Course (MDC) project. It helps households and students understand
            their electricity usage patterns, estimate bills, and identify opportunities
            to save energy — all without requiring smart meters or expensive hardware.

            ## ❓ Problem Statement

            Many households in India receive monthly electricity bills without understanding
            which appliances drive their consumption or how their usage varies seasonally.
            This lack of visibility makes it difficult to reduce energy waste or plan for
            rising tariffs. WattWise addresses this gap by providing accessible data entry,
            visual analytics, and ML-based forecasting in a simple web interface.

            ## 🎯 Objectives

            1. Enable manual entry and CSV upload of electricity consumption data
            2. Visualize consumption trends with interactive charts
            3. Estimate electricity bills using configurable tariff rates
            4. Predict future consumption using machine learning (Ridge Regression)
            5. Detect unusually high consumption using statistical methods (Z-score)
            6. Generate personalized, data-driven energy-saving recommendations
            7. Provide a complete data management interface with export capabilities
            """)
        with col2:
            st.markdown("""
            ## ✨ Key Features

            | Feature | Description |
            |---------|-------------|
            | 📊 Dashboard | Real-time KPI overview |
            | ➕ Data Entry | Manual + CSV upload |
            | 🧾 Bill Estimator | Flat + slab rate calc |
            | 🔌 Appliance Analyzer | Energy breakdown |
            | 🔮 ML Prediction | Ridge Regression |
            | 🚨 Anomaly Detection | Rolling Z-score |
            | 💡 Recommendations | Rule-based tips |
            | 📁 Reports | CRUD + export |

            ## ⚠️ Limitations

            - Predictions depend on historical data quantity and quality
            - Bill estimates exclude subsidies, taxes, and fuel surcharges
            - Anomaly detection is statistical — not a fault diagnosis tool
            - No real-time meter integration (manual entry only)
            - ML accuracy improves significantly with 12+ months of data
            """)

    with tab_tech:
        st.markdown("""
        ## 🛠️ Technology Stack

        | Component | Technology | Purpose |
        |-----------|------------|---------|
        | Language | Python 3.14 | Core programming language |
        | Web Framework | Streamlit 1.56 | Interactive web UI |
        | Data Processing | Pandas 3.0, NumPy 2.4 | DataFrames, numerical ops |
        | Machine Learning | Scikit-learn 1.8 | Ridge Regression, StandardScaler |
        | Visualization | Plotly 6.7 | Interactive charts |
        | Database | SQLite3 (built-in) | Local persistent storage |
        | Data Input | Manual form + CSV upload | User data entry |

        ## 🏗️ Architecture

        ```
        User (Browser)
            ↕ HTTP
        Streamlit App (app.py)
            ↕
        Pages (dashboard, prediction, etc.)
            ↕
        Core Modules (database, bill_calculator, prediction_model, etc.)
            ↕
        SQLite Database (data/wattwise.db)
        ```

        ## 📊 Data Flow

        1. User enters data via form or CSV upload
        2. `data_processor.py` validates and cleans the data
        3. `database.py` stores records in SQLite
        4. Pages query the database and pass data to ML/analytics modules
        5. Results are visualized with Plotly and displayed in Streamlit

        ## 🔒 Privacy

        All data is stored locally in a SQLite file on your own machine.
        No data is sent to external servers. No API keys required.
        """)

    with tab_ml:
        st.markdown("""
        ## 🤖 Machine Learning Methodology

        ### Model: Ridge Regression (scikit-learn)

        **Why Ridge Regression?**
        - Simple, interpretable, and appropriate for small datasets
        - Regularization (L2 penalty) prevents overfitting on limited data
        - Handles correlated features better than ordinary least squares
        - Suitable for time-series regression with engineered features

        ### Feature Engineering

        | Feature | Description | Captures |
        |---------|-------------|---------|
        | `month_num` | Month of year (1–12) | Seasonality |
        | `year` | Calendar year | Long-term trend |
        | `row_index` | Sequential position | Time trend proxy |
        | `lag_1` | Previous record's kWh | Autocorrelation |
        | `rolling_mean_3` | 3-period rolling average | Smoothed signal |

        ### Train/Test Strategy

        - **≥ 12 records:** Time-aware split (last 20% = test set)
        - **6–11 records:** Train on all data, no evaluation split
        - **3–5 records:** Weighted moving average (fallback)
        - **< 3 records:** Prediction not available

        ⚠️ **No data leakage:** Lag features use shifted values so future
        information never reaches the model during training.

        ### Evaluation

        **MAE (Mean Absolute Error)** — the average absolute difference
        between predicted and actual kWh values. Reported when a test
        split is available.

        ### Anomaly Detection: Rolling Z-Score

        ```
        Z = (current_kwh - rolling_mean) / rolling_std
        Flag as anomaly if Z > 2.0 (2 standard deviations above rolling avg)
        ```
        """)

    with tab_db:
        st.markdown("""
        ## 🗄️ Database Design

        **Database:** SQLite (file: `data/wattwise.db`)

        ### Table: `consumption`

        | Column | Type | Description |
        |--------|------|-------------|
        | id | INTEGER PK | Auto-increment primary key |
        | date | TEXT | Reading date (YYYY-MM-DD) |
        | month | TEXT | Month period (YYYY-MM) |
        | kwh | REAL | Consumption in kWh (≥ 0) |
        | tariff | REAL | Tariff in ₹/kWh (> 0) |
        | category | TEXT | Usage category |
        | notes | TEXT | Optional notes |
        | is_sample | INTEGER | 1 = demo data, 0 = user data |
        | created_at | TEXT | Record creation timestamp |

        ### Table: `appliances`

        | Column | Type | Description |
        |--------|------|-------------|
        | id | INTEGER PK | Auto-increment primary key |
        | name | TEXT | Appliance name |
        | power_watts | REAL | Rated power in watts |
        | quantity | INTEGER | Number of units |
        | hours_per_day | REAL | Daily usage hours |
        | category | TEXT | Appliance category |
        | notes | TEXT | Optional notes |
        | is_sample | INTEGER | 1 = demo data, 0 = user data |
        | created_at | TEXT | Record creation timestamp |

        ### Key Design Decisions
        - `is_sample` flag cleanly separates demo from real data
        - `month` column (derived from date) speeds up monthly aggregations
        - SQLite is serverless — no installation or configuration required
        - CHECK constraints prevent negative kWh and zero tariff at the DB level
        """)

    with tab_files:
        st.markdown("""
        ## 📁 Source File Guide

        Understanding these files will help you explain the project during evaluation:

        ### Core Modules (Backend)

        | File | Purpose |
        |------|---------|
        | `database.py` | All SQLite operations: create tables, CRUD, queries |
        | `data_processor.py` | CSV validation, KPI calculation, data cleaning |
        | `bill_calculator.py` | Flat-rate and slab-based bill calculation; appliance energy formula |
        | `prediction_model.py` | Ridge Regression model training, feature engineering, prediction |
        | `anomaly_detector.py` | Rolling Z-score anomaly detection algorithm |
        | `recommendations.py` | Rule-based energy-saving tip generation |
        | `sample_data.py` | Synthetic demo data generation (reproducible with fixed seed) |

        ### Views / UI Pages (Frontend)

        | File | Page |
        |------|------|
        | `views/dashboard.py` | Main overview with KPIs, charts, and alerts |
        | `views/add_consumption.py` | Manual entry form and CSV upload |
        | `views/bill_estimator.py` | Bill calculation with flat and slab methods |
        | `views/appliance_analyzer.py` | Appliance energy calculation and breakdown |
        | `views/prediction.py` | ML forecasting page with Ridge Regression |
        | `views/anomaly_detection.py` | Unusual consumption visualization |
        | `views/recommendations_page.py` | Energy-saving recommendations |
        | `views/reports.py` | Data management: view, edit, delete, export |
        | `views/about.py` | This page — project documentation |

        ### Entry Point

        | File | Purpose |
        |------|---------|
        | `app.py` | Main Streamlit app, sidebar navigation, page routing |
        | `requirements.txt` | Python package dependencies |
        | `tests/test_modules.py` | Automated tests for core functionality |

        ## 🚀 Running the Application

        ```bash
        cd wattwise
        streamlit run app.py
        ```
        Then open http://localhost:8501 in your browser.
        """)

    st.markdown("---")
    st.markdown("""
    <div style='text-align:center; color:#666; font-size:0.85rem; padding:1rem;'>
        <p>⚡ <strong>WattWise</strong> — MDC College Project</p>
        <p>Built with Python · Streamlit · Scikit-learn · Plotly · SQLite</p>
        <p>📌 All data is stored locally. No external APIs required.</p>
    </div>
    """, unsafe_allow_html=True)
