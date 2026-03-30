"""
Reusable charting components for the Streamlit dashboard using Plotly.
"""
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# ── SCIENTIFIC RATIONALE ──────────────────────────────────
# Visualizing epidemiological data requires careful choice of scales 
# (e.g., log scales for early exponential growth) and uncertainty bands
# (for forecasts). These components standardized the visual language.
# ──────────────────────────────────────────────────────────

def get_modern_layout(title=""):
    return dict(
        title=title,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Outfit", color="#334155"),
        xaxis=dict(showgrid=True, gridcolor='rgba(0,0,0,0.05)'),
        yaxis=dict(showgrid=True, gridcolor='rgba(0,0,0,0.05)'),
        template="plotly_white"
    )

def plot_global_timeline(df: pd.DataFrame, metric: str = 'cumulative_cases', title: str = "Global Case Timeline") -> go.Figure:
    """Plots a global timeline of a chosen metric."""
    daily_global = df.groupby('date')[metric].sum().reset_index()
    fig = px.line(daily_global, x='date', y=metric, title=title,
                  color_discrete_sequence=['#2563eb'])
    
    layout = get_modern_layout(title)
    layout['xaxis_title'] = ""
    layout['yaxis_title'] = "Count"
    fig.update_layout(**layout)
    
    # Fill area under curve
    fig.update_traces(fill='tozeroy', fillcolor='rgba(37, 99, 235, 0.1)')
    return fig

def plot_top_countries_bar(df: pd.DataFrame, metric: str = 'risk_score', top_n: int = 10, title: str = "Top Countries by Risk") -> go.Figure:
    """Plots a horizontal bar chart of top countries by metric."""
    top = df.nlargest(top_n, metric).sort_values(metric, ascending=True)
    
    color_scale = "Reds" if "risk" in metric.lower() else "Blues"
    
    fig = px.bar(top, x=metric, y='country', orientation='h', title=title,
                 color=metric, color_continuous_scale=color_scale)
                 
    layout = get_modern_layout(title)
    layout['xaxis_title'] = metric.replace('_', ' ').title()
    layout['yaxis_title'] = ""
    layout['xaxis']['showgrid'] = False
    layout['yaxis']['showgrid'] = False
    fig.update_layout(**layout)
    return fig

def plot_forecast_comparison(df_actual: pd.DataFrame, df_lstm: pd.DataFrame, df_prophet: pd.DataFrame, df_seir: pd.DataFrame) -> go.Figure:
    """
    Plots actual cases along with forecasts from LSTM, Prophet, and SEIR.
    """
    fig = go.Figure()
    
    # Actuals
    fig.add_trace(go.Scatter(
        x=df_actual['date'], y=df_actual['7day_rolling_avg'],
        mode='lines', name='Actual Cases (7D Avg)', line=dict(color='#64748b', width=3)
    ))
    
    # LSTM
    if df_lstm is not None and not df_lstm.empty:
        fig.add_trace(go.Scatter(
            x=df_lstm['date'], y=df_lstm['forecast'],
            mode='lines', name='LSTM Forecast', line=dict(color='#0ea5e9', width=3, dash='dash')
        ))
        
    # Prophet
    if df_prophet is not None and not df_prophet.empty:
        fig.add_trace(go.Scatter(
            x=df_prophet['ds'], y=df_prophet['yhat'],
            mode='lines', name='Prophet Forecast', line=dict(color='#f59e0b', width=3, dash='dot')
        ))
        if 'yhat_upper' in df_prophet.columns and 'yhat_lower' in df_prophet.columns:
             fig.add_trace(go.Scatter(
                x=df_prophet['ds'].tolist() + df_prophet['ds'].tolist()[::-1],
                y=df_prophet['yhat_upper'].tolist() + df_prophet['yhat_lower'].tolist()[::-1],
                fill='toself',
                fillcolor='rgba(245, 158, 11, 0.15)',
                line=dict(color='rgba(255,255,0,0)'),
                hoverinfo="skip",
                name='Prophet 80% CI'
            ))

    # SEIR
    if df_seir is not None and not df_seir.empty:
        fig.add_trace(go.Scatter(
            x=df_seir['date'], y=df_seir['I'],
            mode='lines', name='SEIR Active Infections', line=dict(color='#ef4444', width=3, dash='longdash')
        ))
        
    layout = get_modern_layout("Model Forecast Comparisons")
    layout['xaxis_title'] = "Date"
    layout['yaxis_title'] = "Daily Cases"
    layout['hovermode'] = "x unified"
    layout['legend'] = dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    
    fig.update_layout(**layout)
    return fig

def plot_sparkline(series: pd.Series, color: str = '#2563eb') -> go.Figure:
    """Creates a tiny sparkline figure."""
    fig = go.Figure(go.Scatter(y=series, mode='lines', line=dict(color=color, width=2), fill='tozeroy', fillcolor='rgba(37,99,235,0.2)'))
    fig.update_layout(
        xaxis=dict(visible=False), yaxis=dict(visible=False),
        margin=dict(l=0, r=0, t=0, b=0),
        height=40, width=120,
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)'
    )
    return fig
