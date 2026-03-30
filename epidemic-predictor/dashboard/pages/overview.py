"""
Global Overview Page
"""
import streamlit as st
import pandas as pd
from pathlib import Path
import sys

# Ensure imports work from dashboard
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(PROJECT_ROOT))

from dashboard.components.charts import plot_global_timeline, plot_top_countries_bar

DATA_PATH = PROJECT_ROOT / "data" / "processed" / "merged_covid.csv"
RISK_PATH = PROJECT_ROOT / "data" / "processed" / "risk_scores.csv"

@st.cache_data
def load_data():
    if not DATA_PATH.exists() or not RISK_PATH.exists():
        return None, None
    df = pd.read_csv(DATA_PATH)
    risk_df = pd.read_csv(RISK_PATH)
    return df, risk_df

st.title("🌍 Global Overview")

df, risk_df = load_data()

if df is None:
    st.error("Data not found. Please run the data pipeline first.")
    st.stop()

# Get latest date
latest_date = risk_df['date'].max()
st.subheader(f"Latest Global Metrics (as of {latest_date})")

# KPI Cards
latest_risk = risk_df[risk_df['date'] == latest_date]
latest_data = df[df['date'] == latest_date]

total_cases = latest_data['cumulative_cases'].sum()
total_deaths = latest_data['cumulative_deaths'].sum()
active_countries = latest_data[latest_data['7day_rolling_avg'] > 0]['country'].nunique()
avg_r0 = latest_risk['R_t'].mean()
critical_countries = len(latest_risk[latest_risk['risk_level'] == 'CRITICAL'])

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Cases", f"{total_cases:,.0f}")
col2.metric("Total Deaths", f"{total_deaths:,.0f}")
col3.metric("Active Countries", f"{active_countries}")
col4.metric("Average R0", f"{avg_r0:.2f}")
col5.metric("Critical Risk", f"{critical_countries} countries")

st.markdown("---")

col_a, col_b = st.columns([2, 1])

with col_a:
    st.plotly_chart(plot_global_timeline(df, 'cumulative_cases', "Global Cumulative Cases Timeline"), use_container_width=True)

with col_b:
    st.markdown("### Top Countries by Risk Score")
    st.plotly_chart(plot_top_countries_bar(latest_risk, 'risk_score', 10, ""), use_container_width=True)
