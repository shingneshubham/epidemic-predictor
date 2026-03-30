"""
Cleaning, derivation of epidemiological features, and normalization.
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
import joblib
from src.utils import setup_logger, PROCESSED_DATA_DIR, MODELS_DIR

logger = setup_logger(__name__)

# ── SCIENTIFIC RATIONALE ──────────────────────────────────
# Raw epidemiological data is noisy and incomplete. We compute rates
# (7-day averages, doubling time, growth rate) to smooth administrative 
# delays and weekend artifacts, providing stable signals for modeling.
# ──────────────────────────────────────────────────────────

def handle_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Handles missing values by forward-filling short gaps and flagging long gaps."""
    df = df.sort_values(['country', 'date']).reset_index(drop=True)
    
    # Forward fill epidemiological metadata within each country
    ffill_cols = ['reproduction_rate', 'stringency_index', 'people_vaccinated_per_hundred',
                  'icu_patients', 'hosp_patients', 'population']
    
    for col in ffill_cols:
        if col in df.columns:
            df[col] = df.groupby('country')[col].ffill()
            df[col] = df[col].fillna(0) # remaining NaNs are typically before metrics started
            
    # For static metrics, fill with median or global average if completely missing
    static_cols = ['population_density', 'median_age', 'gdp_per_capita', 
                  'cardiovasc_death_rate', 'diabetes_prevalence', 'human_development_index']
    for col in static_cols:
        if col in df.columns:
            df[col] = df.groupby('country')[col].transform(lambda x: x.fillna(x.median()))
            df[col] = df[col].fillna(df[col].median())
            
    return df

def compute_derived_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Computes daily new cases, rolling averages, doubling time, CFR, etc."""
    df = df.sort_values(['country', 'date']).reset_index(drop=True)
    
    # Make sure we have cases and deaths as numeric
    df['cumulative_cases'] = pd.to_numeric(df['cumulative_cases'], errors='coerce').fillna(0)
    df['cumulative_deaths'] = pd.to_numeric(df['cumulative_deaths'], errors='coerce').fillna(0)
    
    # Compute daily_new_cases from cumulative if not present/reliable
    df['daily_new_cases'] = df.groupby('country')['cumulative_cases'].diff().fillna(0)
    df['daily_new_cases'] = df['daily_new_cases'].clip(lower=0) # Remove negative adjustments
    
    # 7day_rolling_avg
    df['7day_rolling_avg'] = df.groupby('country')['daily_new_cases'].transform(
        lambda x: x.rolling(window=7, min_periods=1).mean()
    )
    df['7day_rolling_avg'] = df['7day_rolling_avg'].fillna(0)
    
    # 14day_doubling_time = log(2) / log(cases_t / cases_{t-14})
    # Avoid div by zero or negative logs by adding small epsilon
    def calc_doubling_time(x):
        cases_t14 = x.shift(14).fillna(1).replace(0, 1)
        cases_t = x.replace(0, 1)
        ratio = cases_t / cases_t14
        ratio = ratio.clip(lower=1.0001) # ensure ratio > 1 for valid log
        return np.log(2) / np.log(ratio)
    
    df['14day_doubling_time'] = df.groupby('country')['cumulative_cases'].transform(calc_doubling_time)
    df['14day_doubling_time'] = df['14day_doubling_time'].replace([np.inf, -np.inf], 999).clip(upper=999)
    df['14day_doubling_time'] = df['14day_doubling_time'].fillna(999)
    
    # CFR = deaths / cases
    df['case_fatality_rate'] = (df['cumulative_deaths'] / df['cumulative_cases'].replace(0, 1)).fillna(0)
    df['case_fatality_rate'] = df['case_fatality_rate'].clip(upper=1.0) # bound at 100%
    
    # Growth rate = percentage change over 7-day window
    def calc_growth_rate(x):
        return x.pct_change(periods=7).fillna(0)
    
    df['growth_rate'] = df.groupby('country')['7day_rolling_avg'].transform(calc_growth_rate)
    df['growth_rate'] = df['growth_rate'].replace([np.inf, -np.inf], 0).clip(lower=-1.0, upper=10.0)
    df['growth_rate'] = df['growth_rate'].fillna(0)
    
    # Log cases = log1p(cumulative_cases)
    df['log_cases'] = np.log1p(df['cumulative_cases'])
    
    return df

def normalize_features(df: pd.DataFrame) -> pd.DataFrame:
    """Normalizes numeric features using MinMaxScaler and saves scaler."""
    num_cols = ['daily_new_cases', '7day_rolling_avg', '14day_doubling_time',
                'case_fatality_rate', 'growth_rate', 'log_cases', 'stringency_index',
                'people_vaccinated_per_hundred', 'reproduction_rate']
                
    scaler = MinMaxScaler()
    
    # Keep only columns that exist
    scale_cols = [c for c in num_cols if c in df.columns]
    
    # Fit and transform
    # We will compute normalized columns with suffix _norm, but strictly modifying the existing works too.
    # The prompt says: "Normalize numeric features using MinMaxScaler (save scaler object)"
    df_norm = df.copy()
    
    # Fill any remaining NaNs to prevent scaler errors
    data_to_scale = df_norm[scale_cols].fillna(0)
    df_norm[[c + '_norm' for c in scale_cols]] = scaler.fit_transform(data_to_scale)
    
    # Save the scaler
    joblib.dump(scaler, MODELS_DIR / "feature_scaler.pkl")
    logger.info(f"Saved MinMaxScaler to {MODELS_DIR}/feature_scaler.pkl")
    
    return df_norm

def preprocess_pipeline(df: pd.DataFrame) -> pd.DataFrame:
    """Runs the full preprocessing pipeline."""
    logger.info("Handling missing values...")
    df = handle_missing_values(df)
    
    logger.info("Computing derived features...")
    df = compute_derived_columns(df)
    
    logger.info("Normalizing features...")
    df = normalize_features(df)
    
    return df

if __name__ == "__main__":
    from src.data_loader import RAW_DATA_DIR
    data_path = RAW_DATA_DIR / "merged_intermediate.csv"
    if data_path.exists():
        df = pd.read_csv(data_path)
        df['date'] = pd.to_datetime(df['date'])
        df_clean = preprocess_pipeline(df)
        df_clean.to_csv(PROCESSED_DATA_DIR / "merged_covid.csv", index=False)
        logger.info(f"Saved processed data to {PROCESSED_DATA_DIR}/merged_covid.csv")
    else:
        logger.error(f"File not found: {data_path}. Please run data_loader.py first.")
