"""
Risk Map Page
"""
import streamlit as st
import pandas as pd
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(PROJECT_ROOT))

from dashboard.components.map_utils import create_risk_choropleth

RISK_PATH = PROJECT_ROOT / "data" / "processed" / "risk_scores.csv"

@st.cache_data
def load_risk_data():
    if not RISK_PATH.exists():
        return None
    df = pd.read_csv(RISK_PATH)
    return df

st.title("🗺️ Interactive Risk Map")

risk_df = load_risk_data()

if risk_df is None:
    st.error("Risk data not found. Run risk_scorer first.")
    st.stop()

# Slider for date
dates = sorted(risk_df['date'].unique())
selected_date = st.select_slider("Select Date", options=dates, value=dates[-1])

st.plotly_chart(create_risk_choropleth(risk_df, selected_date), use_container_width=True)
