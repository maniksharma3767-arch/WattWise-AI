import streamlit as st


def render_landing_page():
    # Inject custom CSS for premium dark-energy SaaS aesthetic and layout
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

        /* Hide default Streamlit chrome on the landing page */
        header[data-testid="stHeader"] {display: none !important;}
        footer {display: none !important;}
        #MainMenu {display: none !important;}
        section[data-testid="stSidebar"] {display: none !important;}

        /* Base App Container */
        .stApp {
            background: radial-gradient(circle at 15% 10%, #062822 0%, #070d19 45%, #040811 100%) !important;
            color: #F8FAFC !important;
            font-family: 'Inter', sans-serif !important;
        }

        .block-container {
            padding-top: 1.5rem !important;
            padding-bottom: 3rem !important;
            max-width: 1200px !important;
        }

        /* Smooth Scrolling */
        html {
            scroll-behavior: smooth;
        }

        /* Custom Primary CTA Buttons (Streamlit native buttons styled as SaaS CTAs) */
        div.stButton > button {
            background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
            color: #022C22 !important;
            font-weight: 700 !important;
            font-size: 0.95rem !important;
            border: 1px solid rgba(52, 211, 153, 0.5) !important;
            border-radius: 10px !important;
            padding: 0.65rem 1.5rem !important;
            box-shadow: 0 0 20px rgba(16, 185, 129, 0.35) !important;
            transition: all 0.25s ease !important;
            width: 100%;
        }

        div.stButton > button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 0 32px rgba(16, 185, 129, 0.65) !important;
            background: linear-gradient(135deg, #34D399 0%, #10B981 100%) !important;
            color: #022C22 !important;
        }

        /* Navigation Bar */
        .nav-container {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.75rem 1.25rem;
            background: rgba(15, 23, 42, 0.55);
            backdrop-filter: blur(14px);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 14px;
            margin-bottom: 2.5rem;
        }
        .brand-logo {
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 1.35rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: #FFFFFF;
            text-decoration: none;
        }
        .brand-badge {
            background: rgba(16, 185, 129, 0.15);
            border: 1px solid rgba(16, 185, 129, 0.4);
            color: #34D399;
            padding: 4px 9px;
            border-radius: 8px;
            font-size: 1.1rem;
        }
        .nav-links {
            display: flex;
            gap: 2rem;
        }
        .nav-links a {
            color: #CBD5E1;
            text-decoration: none;
            font-size: 0.92rem;
            font-weight: 500;
            transition: color 0.2s ease;
        }
        .nav-links a:hover {
            color: #34D399;
        }

        /* Hero Section */
        .hero-pill {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            background: rgba(16, 185, 129, 0.12);
            border: 1px solid rgba(16, 185, 129, 0.3);
            color: #34D399;
            padding: 6px 14px;
            border-radius: 999px;
            font-size: 0.82rem;
            font-weight: 600;
            margin-bottom: 1.25rem;
        }
        .pulse-dot {
            width: 8px;
            height: 8px;
            background-color: #10B981;
            border-radius: 50%;
            box-shadow: 0 0 0 rgba(16, 185, 129, 0.7);
            animation: pulse 2s infinite;
        }
        @keyframes pulse {
            0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }
            70% { box-shadow: 0 0 0 10px rgba(16, 185, 129, 0); }
            100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
        }
        .hero-title {
            font-size: 3.1rem;
            font-weight: 800;
            line-height: 1.12;
            letter-spacing: -0.03em;
            color: #FFFFFF;
            margin-bottom: 1.15rem;
        }
        .hero-title span {
            background: linear-gradient(90deg, #34D399 0%, #38BDF8 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero-subtitle {
            font-size: 1.08rem;
            line-height: 1.65;
            color: #94A3B8;
            margin-bottom: 1.85rem;
            max-width: 540px;
        }
        .secondary-btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 100%;
            padding: 0.65rem 1.25rem;
            border-radius: 10px;
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.14);
            color: #F8FAFC !important;
            text-decoration: none;
            font-weight: 600;
            font-size: 0.95rem;
            transition: all 0.2s ease;
        }
        .secondary-btn:hover {
            background: rgba(255, 255, 255, 0.1);
            border-color: rgba(52, 211, 153, 0.45);
            color: #34D399 !important;
        }

        /* Hero Right Preview Mockup */
        .dashboard-preview {
            background: linear-gradient(145deg, rgba(15, 23, 42, 0.85), rgba(6, 40, 34, 0.65));
            border: 1px solid rgba(52, 211, 153, 0.28);
            border-radius: 18px;
            padding: 1.5rem;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.6), 0 0 40px rgba(16, 185, 129, 0.14);
            backdrop-filter: blur(16px);
        }
        .preview-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1.25rem;
            padding-bottom: 0.75rem;
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        }
        .metric-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 0.85rem;
            margin-bottom: 1.25rem;
        }
        .metric-box {
            background: rgba(2, 6, 23, 0.55);
            border: 1px solid rgba(255, 255, 255, 0.06);
            border-radius: 12px;
            padding: 0.9rem;
        }
        .metric-label {
            font-size: 0.75rem;
            color: #94A3B8;
            margin-bottom: 0.25rem;
        }
        .metric-val {
            font-size: 1.35rem;
            font-weight: 700;
            color: #FFFFFF;
        }
        .metric-tag {
            font-size: 0.72rem;
            color: #34D399;
            margin-top: 0.2rem;
        }
        .chart-bars {
            display: flex;
            align-items: flex-end;
            justify-content: space-between;
            height: 110px;
            padding: 0.75rem 0.5rem 0.25rem 0.5rem;
            background: rgba(2, 6, 23, 0.45);
            border-radius: 12px;
            border: 1px solid rgba(255, 255, 255, 0.05);
            gap: 8px;
        }
        .bar {
            flex: 1;
            border-radius: 6px 6px 2px 2px;
            background: linear-gradient(180deg, #34D399 0%, rgba(16, 185, 129, 0.25) 100%);
            transition: height 0.4s ease;
        }
        .bar.anomaly {
            background: linear-gradient(180deg, #F59E0B 0%, rgba(245, 158, 11, 0.25) 100%);
        }

        /* Section Headers */
        .section-header {
            text-align: center;
            margin-top: 4.5rem;
            margin-bottom: 2.75rem;
        }
        .section-eyebrow {
            color: #34D399;
            font-size: 0.82rem;
            font-weight: 700;
            letter-spacing: 0.1em;
            text-transform: uppercase;
            margin-bottom: 0.5rem;
        }
        .section-title {
            font-size: 2.2rem;
            font-weight: 800;
            color: #FFFFFF;
            letter-spacing: -0.02em;
            margin-bottom: 0.65rem;
        }
        .section-desc {
            color: #94A3B8;
            font-size: 1rem;
            max-width: 600px;
            margin: 0 auto;
        }

        /* Feature Cards */
        .feature-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 1.25rem;
        }
        .feature-card {
            background: rgba(15, 23, 42, 0.55);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 16px;
            padding: 1.65rem;
            transition: all 0.25s ease;
        }
        .feature-card:hover {
            transform: translateY(-4px);
            border-color: rgba(52, 211, 153, 0.4);
            background: rgba(15, 23, 42, 0.85);
            box-shadow: 0 12px 30px rgba(0, 0, 0, 0.35);
        }
        .feature-icon {
            width: 44px;
            height: 44px;
            border-radius: 10px;
            background: rgba(16, 185, 129, 0.14);
            border: 1px solid rgba(16, 185, 129, 0.3);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.3rem;
            margin-bottom: 1.15rem;
        }
        .feature-title {
            font-size: 1.12rem;
            font-weight: 700;
            color: #FFFFFF;
            margin-bottom: 0.5rem;
        }
        .feature-text {
            font-size: 0.92rem;
            line-height: 1.6;
            color: #94A3B8;
        }

        /* How It Works Steps */
        .steps-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 1.5rem;
        }
        .step-card {
            background: linear-gradient(180deg, rgba(15, 23, 42, 0.7) 0%, rgba(6, 40, 34, 0.35) 100%);
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-radius: 16px;
            padding: 1.75rem;
            position: relative;
        }
        .step-num {
            font-size: 0.8rem;
            font-weight: 800;
            color: #022C22;
            background: #34D399;
            padding: 4px 10px;
            border-radius: 6px;
            display: inline-block;
            margin-bottom: 1rem;
        }

        /* Why WattWise Section */
        .why-box {
            background: rgba(15, 23, 42, 0.6);
            border: 1px solid rgba(52, 211, 153, 0.22);
            border-radius: 20px;
            padding: 2.5rem;
            margin-top: 4rem;
        }
        .why-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 1.15rem;
            margin-top: 1.5rem;
        }
        .why-item {
            display: flex;
            align-items: center;
            gap: 12px;
            background: rgba(2, 6, 23, 0.45);
            padding: 1rem 1.25rem;
            border-radius: 12px;
            border: 1px solid rgba(255, 255, 255, 0.06);
            color: #E2E8F0;
            font-weight: 500;
            font-size: 0.96rem;
        }
        .check-badge {
            color: #34D399;
            font-weight: 800;
            font-size: 1.1rem;
        }

        /* Final CTA Banner */
        .final-cta {
            margin-top: 4.5rem;
            padding: 3.25rem 2rem;
            border-radius: 22px;
            text-align: center;
            background: radial-gradient(circle at center, rgba(16, 185, 129, 0.2) 0%, rgba(15, 23, 42, 0.85) 75%);
            border: 1px solid rgba(52, 211, 153, 0.35);
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45);
        }

        /* Footer */
        .footer-box {
            margin-top: 4rem;
            padding-top: 2rem;
            border-top: 1px solid rgba(255, 255, 255, 0.08);
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 1.5rem;
            color: #64748B;
            font-size: 0.88rem;
        }

        /* Responsive Breakpoints */
        @media (max-width: 900px) {
            .feature-grid, .steps-grid, .why-grid {
                grid-template-columns: 1fr;
            }
            .hero-title {
                font-size: 2.35rem;
            }
            .nav-links {
                display: none;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # Helper to switch cleanly to the existing dashboard
    def go_to_dashboard():
        st.session_state["active_view"] = "app"
        st.session_state["nav_selection"] = "📊  Dashboard"
        st.rerun()

    # ---------------------------------------------------------
    # A. NAVIGATION BAR
    # ---------------------------------------------------------
    nav_col1, nav_col2 = st.columns([4.2, 1.1], vertical_alignment="center")
    with nav_col1:
        st.markdown(
            """
            <div id="home" class="nav-container" style="margin-bottom: 0;">
                <a href="#home" class="brand-logo">
                    <span class="brand-badge">⚡</span> WattWise
                </a>
                <div class="nav-links">
                    <a href="#home">Home</a>
                    <a href="#features">Features</a>
                    <a href="#how-it-works">How It Works</a>
                    <a href="#about">About</a>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with nav_col2:
        if st.button("Try WattWise →", key="nav_cta"):
            go_to_dashboard()

    st.markdown("<div style='height: 2.25rem;'></div>", unsafe_allow_html=True)

    # ---------------------------------------------------------
    # B. HERO SECTION
    # ---------------------------------------------------------
    hero_left, hero_right = st.columns([1.15, 1], gap="large", vertical_alignment="center")

    with hero_left:
        st.markdown(
            """
            <div class="hero-pill">
                <span class="pulse-dot"></span> AI-Powered Energy Intelligence
            </div>
            <h1 class="hero-title">
                Take Control of Your Energy. <span>Power a Smarter Future.</span>
            </h1>
            <p class="hero-subtitle">
                Understand your electricity consumption, predict future usage, detect unusual patterns,
                and discover smarter ways to save energy with AI-powered insights.
            </p>
            """,
            unsafe_allow_html=True,
        )

        cta1, cta2 = st.columns([1.1, 1], gap="medium")
        with cta1:
            if st.button("Try WattWise →", key="hero_cta"):
                go_to_dashboard()
        with cta2:
            st.markdown(
                '<a href="#features" class="secondary-btn">Explore Features</a>',
                unsafe_allow_html=True,
            )

    with hero_right:
        st.markdown(
            """
            <div class="dashboard-preview">
                <div class="preview-header">
                    <span style="font-weight: 700; font-size: 0.92rem; color: #F8FAFC;">⚡ Live Consumption Telemetry</span>
                    <span style="font-size: 0.75rem; color: #34D399; background: rgba(16,185,129,0.15); padding: 3px 9px; border-radius: 6px;">ML Model Active</span>
                </div>
                <div class="metric-grid">
                    <div class="metric-box">
                        <div class="metric-label">Predicted Monthly Load</div>
                        <div class="metric-val">418.4 kWh</div>
                        <div class="metric-tag">↓ 8.4% vs. prior cycle</div>
                    </div>
                    <div class="metric-box">
                        <div class="metric-label">Estimated Tariff Bill</div>
                        <div class="metric-val">₹3,140</div>
                        <div class="metric-tag">✓ Within target budget</div>
                    </div>
                </div>
                <div style="font-size: 0.78rem; color: #94A3B8; margin-bottom: 0.5rem; display: flex; justify-content: space-between;">
                    <span>7-Day Load & Anomaly Scan</span>
                    <span style="color: #F59E0B;">● 1 Spike Flagged</span>
                </div>
                <div class="chart-bars">
                    <div class="bar" style="height: 48%;"></div>
                    <div class="bar" style="height: 62%;"></div>
                    <div class="bar" style="height: 55%;"></div>
                    <div class="bar anomaly" style="height: 92%;" title="Unusual spike detected"></div>
                    <div class="bar" style="height: 58%;"></div>
                    <div class="bar" style="height: 45%;"></div>
                    <div class="bar" style="height: 51%;"></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ---------------------------------------------------------
    # C. FEATURES SECTION
    # ---------------------------------------------------------
    st.markdown(
        """
        <div id="features" class="section-header">
            <div class="section-eyebrow">Core Capabilities</div>
            <h2 class="section-title">Intelligent Analytics Built for Modern Grids</h2>
            <p class="section-desc">
                From machine learning forecasts to granular appliance breakdowns, WattWise turns raw meter readings into actionable clarity.
            </p>
        </div>

        <div class="feature-grid">
            <div class="feature-card">
                <div class="feature-icon">📈</div>
                <div class="feature-title">AI Consumption Forecasting</div>
                <div class="feature-text">Predict future electricity consumption using machine learning models trained on your historical usage trends.</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">🚨</div>
                <div class="feature-title">Anomaly Detection</div>
                <div class="feature-text">Identify unusual electricity consumption patterns and unexpected load spikes before they inflate your bill.</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">🔌</div>
                <div class="feature-title">Appliance Intelligence</div>
                <div class="feature-text">Understand how much electricity individual appliances consume to pinpoint high-draw household devices.</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">🧾</div>
                <div class="feature-title">Smart Bill Estimation</div>
                <div class="feature-text">Estimate electricity bills accurately based on projected kWh consumption and applicable slab tariffs.</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">🌱</div>
                <div class="feature-title">Energy Optimization</div>
                <div class="feature-text">Receive personalized, data-backed recommendations to reduce electricity waste and balance peak loads.</div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">📊</div>
                <div class="feature-title">Consumption Analytics</div>
                <div class="feature-text">Explore electricity usage through interactive charts, time-of-day heatmaps, and visual insights.</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ---------------------------------------------------------
    # D. HOW IT WORKS SECTION
    # ---------------------------------------------------------
    st.markdown(
        """
        <div id="how-it-works" class="section-header">
            <div class="section-eyebrow">Workflow</div>
            <h2 class="section-title">From Raw Data to Smarter Savings in Three Steps</h2>
            <p class="section-desc">
                No complex hardware required. Upload your readings and let WattWise handle the modeling.
            </p>
        </div>

        <div class="steps-grid">
            <div class="step-card">
                <span class="step-num">STEP 01</span>
                <div class="feature-title">Enter Your Data</div>
                <div class="feature-text">Add electricity consumption information manually or upload a structured CSV file of your meter logs.</div>
            </div>
            <div class="step-card">
                <span class="step-num">STEP 02</span>
                <div class="feature-title">Analyze with AI</div>
                <div class="feature-text">WattWise processes your data with ML algorithms to identify underlying trends, anomalies, and appliance loads.</div>
            </div>
            <div class="step-card">
                <span class="step-num">STEP 03</span>
                <div class="feature-title">Save Energy</div>
                <div class="feature-text">Get clear forecasts, bill estimates, and tailored recommendations to optimize your ongoing energy usage.</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ---------------------------------------------------------
    # E. WHY WATTWISE SECTION
    # ---------------------------------------------------------
    st.markdown(
        """
        <div id="about" class="why-box">
            <div style="text-align: center; max-width: 650px; margin: 0 auto;">
                <div class="section-eyebrow">Why WattWise</div>
                <h2 class="section-title" style="font-size: 1.95rem;">Clarity Over Guesswork</h2>
                <p class="section-desc">
                    Traditional utility bills only tell you what you spent after the cycle ends. WattWise gives you proactive visibility while you can still act on it.
                </p>
            </div>
            <div class="why-grid">
                <div class="why-item"><span class="check-badge">✓</span> Data-driven energy insights</div>
                <div class="why-item"><span class="check-badge">✓</span> Smarter electricity consumption habits</div>
                <div class="why-item"><span class="check-badge">✓</span> Early identification of unusual usage</div>
                <div class="why-item"><span class="check-badge">✓</span> Better energy management decisions</div>
                <div class="why-item" style="grid-column: span 2;"><span class="check-badge">✓</span> Potential cost and energy savings through targeted optimization</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ---------------------------------------------------------
    # F. FINAL CALL-TO-ACTION SECTION
    # ---------------------------------------------------------
    st.markdown(
        """
        <div class="final-cta">
            <h2 class="section-title" style="font-size: 2.3rem; margin-bottom: 0.75rem;">
                Your Energy. Your Insights. Your Control.
            </h2>
            <p class="section-desc" style="margin-bottom: 2rem; color: #CBD5E1;">
                Start understanding your electricity consumption and make smarter energy decisions today.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    _, final_btn_col, _ = st.columns([1.3, 1, 1.3])
    with final_btn_col:
        st.markdown("<div style='margin-top: -1.1rem;'></div>", unsafe_allow_html=True)
        if st.button("Try WattWise Now →", key="final_cta"):
            go_to_dashboard()

    # ---------------------------------------------------------
    # G. FOOTER
    # ---------------------------------------------------------
    st.markdown(
        """
        <div class="footer-box">
            <div>
                <div class="brand-logo" style="font-size: 1.15rem; margin-bottom: 0.35rem;">
                    <span class="brand-badge" style="font-size: 0.9rem;">⚡</span> WattWise
                </div>
                <div>AI-Based Electricity Consumption Analyzer & Energy Intelligence Platform.</div>
            </div>
            <div class="nav-links" style="display: flex; gap: 1.5rem;">
                <a href="#home">Home</a>
                <a href="#features">Features</a>
                <a href="#how-it-works">How It Works</a>
                <a href="#about">About</a>
            </div>
            <div>© 2026 WattWise. All rights reserved.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
