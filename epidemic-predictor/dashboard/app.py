"""
Main Entry point for the Epidemic Spread Prediction Dashboard.
"""
import streamlit as st
from pathlib import Path

# ── SCIENTIFIC RATIONALE ──────────────────────────────────
# A centralized dashboard architecture allows non-technical stakeholders
# to interactively explore epidemiological forecasts and risk assessments,
# democratizing access to complex analytical results.
# ──────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Epidemic Spread Predictor",
    page_icon="🦠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Shared CSS for light theme adjustments and ultra-modern UI/UX
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Global App Background */
    .stApp {
        background: radial-gradient(circle at top left, #f8fafc 0%, #f1f5f9 100%);
        color: #1e293b;
    }
    
    /* Main Content Padding */
    .block-container {
        padding-top: 3rem;
        max-width: 1400px;
    }

    /* Headings */
    h1 {
        background: -webkit-linear-gradient(45deg, #1e293b, #3b82f6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        letter-spacing: -1px;
    }
    h2, h3 {
        color: #334155;
        font-weight: 600;
    }
    
    /* Metrics / KPI Cards styled with modern clean look */
    [data-testid="stMetricValue"] {
        font-size: 2.2rem !important;
        font-weight: 800;
        color: #2563eb;
    }
    [data-testid="stMetricLabel"] {
        font-size: 1rem !important;
        color: #64748b !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    [data-testid="stMetricDelta"] {
        font-size: 0.9rem !important;
    }
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        transition: transform 0.3s ease, box-shadow 0.3s ease, border-color 0.3s ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-4px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        border-color: #cbd5e1;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #f8fafc !important;
        border-right: 1px solid #e2e8f0;
    }
    
    /* Alerts / Info Boxes */
    .stAlert {
        border-radius: 12px;
        border-left: 5px solid #2563eb;
        background-color: #eff6ff !important;
        color: #1e293b !important;
    }

    /* Buttons */
    .stButton>button {
        background: linear-gradient(90deg, #2563eb 0%, #1d4ed8 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 2rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        box-shadow: 0 4px 10px rgba(37, 99, 235, 0.2);
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: scale(1.02);
        box-shadow: 0 6px 15px rgba(37, 99, 235, 0.3);
        color: white;
    }

    /* Expander / Accordion */
    .streamlit-expanderHeader {
        background-color: #f8fafc !important;
        border-radius: 8px !important;
        transition: background-color 0.3s ease;
    }
    .streamlit-expanderHeader:hover {
        background-color: #f1f5f9 !important;
    }
</style>
""", unsafe_allow_html=True)

st.title("🦠 Epidemic Spread Prediction & Visualization System")
st.markdown("""
Welcome to the Epidemic Spread Prediction System. This tool provides actionable insights into COVID-19 
trajectories using epidemiological modeling (SEIR) and machine learning (LSTM, Prophet).

### Navigation
Please select a page from the sidebar to begin:
- **Global Overview**: High-level KPIs and historical trends.
- **Country-Level Forecast**: Detailed multi-model predictions and SEIR fitting.
- **Risk Map**: Interactive choropleth of composite outbreak risk scores.
- **Hotspot Detection**: Geospatial clustering of emerging and critical active outbreaks.
- **Insights Methodology**: Model methodologies and insights.
""")

st.info("👈 Use the sidebar to navigate between analysis modules.")

st.sidebar.title("Epidemic Predictor")

