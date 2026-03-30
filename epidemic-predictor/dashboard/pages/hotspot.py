"""
Hotspot Detection Page
"""
import streamlit as st
import pandas as pd
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(PROJECT_ROOT))

from dashboard.components.map_utils import create_hotspot_map

HOTSPOT_PATH = PROJECT_ROOT / "data" / "processed" / "hotspots_weekly.csv"

@st.cache_data
def load_hotspot_data():
    if not HOTSPOT_PATH.exists():
        return None
    df = pd.read_csv(HOTSPOT_PATH)
    return df

st.title("🔥 Hotspot Detection")
st.markdown("Geospatial clustering identifies emerging zones of biological threat before they reach critical magnitude.")

df = load_hotspot_data()

if df is None:
    st.error("Hotspot data not found. Run hotspot_detector first.")
    st.stop()

# Map
latest_date = df['date'].max()
st.subheader(f"Global Hotspots Clusters (as of {latest_date})")

st.plotly_chart(create_hotspot_map(df, latest_date), use_container_width=True)

# Alerts
latest_df = df[df['date'] == latest_date]
accelerating = latest_df[latest_df['accelerating_outbreak'] == True]

if not accelerating.empty:
    st.error(f"🚨 Accelerating Outbreaks Detected in {len(accelerating)} countries: " + ", ".join(accelerating['country'].tolist()))

# Table
st.subheader("Critical & Active Hotspots")
critical = latest_df[latest_df['cluster_label'].isin(['Critical', 'Active'])]
st.dataframe(critical[['country', 'cluster_label', 'stat_threshold_hotspot', 'accelerating_outbreak']], use_container_width=True)
