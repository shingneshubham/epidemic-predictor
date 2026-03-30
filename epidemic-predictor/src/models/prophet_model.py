"""
Facebook Prophet Forecaster.
"""
import pandas as pd
import numpy as np
from prophet import Prophet
from prophet.diagnostics import cross_validation, performance_metrics
import matplotlib.pyplot as plt
from src.utils import setup_logger, MODELS_DIR

logger = setup_logger(__name__)

# ── SCIENTIFIC RATIONALE ──────────────────────────────────
# Prophet inherently decomposes time series into trend, seasonality,
# and holiday/changepoint effects. By providing policy indices
# (stringency) and vaccination rates as external regressors, we adjust
# the baseline transmission trajectory for human interventions.
# ──────────────────────────────────────────────────────────

def train_prophet(country_df: pd.DataFrame, regressors: list = None) -> Prophet:
    """
    Trains a Prophet model for a specific country.
    Expects dataframe with 'date' and '7day_rolling_avg'.
    """
    # Prophet requires 'ds' for dates and 'y' for target
    df = country_df[['date', '7day_rolling_avg']].rename(columns={'date': 'ds', '7day_rolling_avg': 'y'})
    
    if regressors is None:
        regressors = ['stringency_index', 'people_vaccinated_per_hundred']
        
    for reg in regressors:
        if reg in country_df.columns:
            df[reg] = country_df[reg].values
            
    # Initialize Prophet with sensible changepoints flexibility for waves
    model = Prophet(
        yearly_seasonality=False,
        weekly_seasonality=True,
        daily_seasonality=False,
        changepoint_prior_scale=0.1
    )
    
    # Add external regressors
    for reg in regressors:
        if reg in df.columns:
            model.add_regressor(reg)
            
    logger.info("Fitting Prophet model...")
    model.fit(df)
    
    return model

def forecast_prophet(model: Prophet, future_df: pd.DataFrame, days_ahead: int = 60) -> pd.DataFrame:
    """
    Forecasts using fitted Prophet model.
    Note: future_df MUST contain the future values for the regressors.
    In practice for 60 days, we often carry forward the last known policy/vax rate.
    """
    logger.info(f"Forecasting {days_ahead} days ahead with Prophet...")
    future_dates = model.make_future_dataframe(periods=days_ahead)
    
    # Merge future regressor values (assuming future_df has 'ds' and regressor columns)
    future = pd.merge(future_dates, future_df, on='ds', how='left')
    future = future.ffill().bfill() # Forward/backward fill regressors into the future
    
    forecast = model.predict(future)
    return forecast

def cross_validate_prophet(model: Prophet) -> pd.DataFrame:
    """Runs cross validation and returns performance metrics."""
    logger.info("Running Prophet cross-validation...")
    try:
        # Smaller initial/periods to ensure it runs on short histories
        df_cv = cross_validation(model, initial='180 days', period='30 days', horizon='30 days')
        df_p = performance_metrics(df_cv)
        return df_p
    except Exception as e:
        logger.warning(f"Cross-validation failed: {e}")
        return pd.DataFrame()

def plot_prophet_components(model: Prophet, forecast: pd.DataFrame, out_path: str = None):
    """Plots trend, weekly seasonality, and regressor effects."""
    fig = model.plot_components(forecast)
    if out_path:
        fig.savefig(out_path, dpi=300, bbox_inches='tight')
        logger.info(f"Saved Prophet components plot to {out_path}")
    return fig
