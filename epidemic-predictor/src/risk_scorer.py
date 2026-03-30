"""
Composite Outbreak Risk Scoring Engine.
"""
import pandas as pd
import numpy as np
from src.utils import setup_logger, PROCESSED_DATA_DIR

logger = setup_logger(__name__)

# ── SCIENTIFIC RATIONALE ──────────────────────────────────
# A single indicator (like case count) is insufficient to gauge risk.
# This composite index weighs current trajectory (growth rate, R_t), 
# momentum (doubling time), healthcare vulnerability (ICU capacity),
# and shield factors (vaccination). This creates a holistic risk profile.
# ──────────────────────────────────────────────────────────

def compute_risk_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes a composite OUTBREAK RISK SCORE (0–100) per country per week/day.
    
    Weights:
      - growth_rate (weight: 30%) -> higher = worse
      - reproduction_rate R(t) > 1 flag (weight: 25%) -> binary or continuous penalty
      - 14day_doubling_time (weight: 20%) -> shorter = worse
      - healthcare_capacity_proxy (weight: 15%) -> lower beds / higher usage = worse
      - vaccination_coverage (weight: 10%, inverse) -> lower vax = worse
    """
    logger.info("Computing Composite Outbreak Risk Scores...")
    res = df.copy()
    
    # 1. Growth Rate (0 to 1) 
    g_rate = res['growth_rate'].clip(lower=-0.5, upper=2.0)
    g_norm = (g_rate - (-0.5)) / (2.0 - (-0.5)) 
    
    # 2. Reproduction Rate (0 to 1)
    rt = res['reproduction_rate'].fillna(1.0).clip(lower=0.5, upper=2.5)
    rt_norm = (rt - 0.5) / (2.5 - 0.5)
    
    # 3. 14-day Doubling Time (0 to 1, inverted)
    # High inverse = high risk. Max risk at 3 days (1/3=0.33), min risk at 100 days (0.01)
    inv_dt = 1.0 / res['14day_doubling_time'].replace(0, 0.1)
    inv_dt_clipped = inv_dt.clip(lower=0.01, upper=0.33)
    dt_norm = (inv_dt_clipped - 0.01) / (0.33 - 0.01)
    
    # 4. Healthcare Capacity Proxy (0 to 1) -> we use ICU per 1M pop
    icu_per_pop = (res['icu_patients'] / res['population']) * 1_000_000
    icu_per_pop = icu_per_pop.fillna(0).clip(upper=100)
    hc_norm = icu_per_pop / 100.0
    
    # 5. Vaccination Coverage (0 to 1, inverse)
    vax = res['people_vaccinated_per_hundred'].fillna(0).clip(upper=100)
    vax_norm = 1.0 - (vax / 100.0)
    
    # Combine with weights
    risk_score = (
        0.30 * g_norm +
        0.25 * rt_norm +
        0.20 * dt_norm +
        0.15 * hc_norm +
        0.10 * vax_norm
    ) * 100
    
    res['risk_score'] = risk_score.fillna(0).clip(lower=0, upper=100).round(2)
    
    # Classify Risk Level
    def classify_risk(score):
        if score <= 30: return 'LOW'
        elif score <= 60: return 'MODERATE'
        elif score <= 80: return 'HIGH'
        else: return 'CRITICAL'
        
    res['risk_level'] = res['risk_score'].apply(classify_risk)
    res['R_t'] = res['reproduction_rate']
    res['doubling_time'] = res['14day_doubling_time']
    
    out_cols = ['country', 'date', 'risk_score', 'risk_level', 'growth_rate', 'R_t', 'doubling_time']
    final_df = res[out_cols]
    
    out_path = PROCESSED_DATA_DIR / "risk_scores.csv"
    final_df.to_csv(out_path, index=False)
    logger.info(f"Saved risk scores to {out_path}")
    
    return final_df

if __name__ == "__main__":
    data_path = PROCESSED_DATA_DIR / "merged_covid.csv"
    if data_path.exists():
        df = pd.read_csv(data_path)
        compute_risk_score(df)
    else:
        logger.error(f"File not found: {data_path}")
