"""
Mapping components using Plotly Choropleth and Folium.
"""
import plotly.express as px
import numpy as np
import pandas as pd

# ── SCIENTIFIC RATIONALE ──────────────────────────────────
# Geospatial maps immediately communicate border risks, 
# cluster expansions, and global risk distributions.
# Plotly delivers fast chloropleths mapping iso limits effectively.
# ──────────────────────────────────────────────────────────

def create_risk_choropleth(df: pd.DataFrame, date_str: str) -> px.choropleth:
    """Creates a choropleth map colored by risk_score for a specific date."""
    day_df = df[df['date'] == date_str]
    
    fig = px.choropleth(
        day_df,
        locations="country",
        locationmode="country names",
        color="risk_score",
        hover_name="country",
        hover_data=['risk_level', 'R_t', 'doubling_time'],
        color_continuous_scale="RdYlGn_r", 
        range_color=[0, 100],
        title=f"Global Outbreak Risk Map - {date_str}"
    )
    
    fig.update_geos(
        showcountries=True, countrycolor="rgba(0,0,0,0.1)",
        bgcolor='rgba(0,0,0,0)',
        coastlinecolor="rgba(0,0,0,0.1)",
        projection_type="natural earth",
        showframe=False
    )
    
    fig.update_layout(
        margin={"r":0,"t":50,"l":0,"b":0},
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Outfit", color="#334155", size=14),
        title_font=dict(size=22, color="#1e293b")
    )
    return fig

def create_hotspot_map(df: pd.DataFrame, date_str: str):
    """Creates a Plotly scatter_geo map with marker clusters for hotspots."""
    day_df = df[df['date'] == date_str].copy()
    
    color_map = {
        'Critical': '#ef4444',
        'Active': '#f59e0b',
        'Emerging': '#3b82f6',
        'Contained': '#10b981',
        'Unknown': 'rgba(0,0,0,0.1)'
    }
    
    if 'accelerating_outbreak' in day_df.columns:
        sizes = np.where(day_df['accelerating_outbreak'], 18, 8)
    else:
        sizes = np.ones(len(day_df)) * 8

    fig = px.scatter_geo(
        day_df,
        locations="country",
        locationmode="country names",
        color="cluster_label",
        color_discrete_map=color_map,
        hover_name="country",
        hover_data=['stat_threshold_hotspot', 'accelerating_outbreak'],
        size=sizes,
        title=f"Global Hotspot Clusters - {date_str}"
    )
    
    fig.update_geos(
        showcountries=True, countrycolor="rgba(0,0,0,0.1)",
        bgcolor='rgba(0,0,0,0)',
        coastlinecolor="rgba(0,0,0,0.1)",
        showframe=False,
        projection_type="natural earth"
    )
    
    fig.update_layout(
        margin={"r":0,"t":50,"l":0,"b":0},
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Outfit", color="#334155", size=14),
        title_font=dict(size=22, color="#1e293b")
    )
    
    return fig
