"""
Geospatial Hotspot Detector.
"""
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from src.utils import setup_logger, PROCESSED_DATA_DIR

logger = setup_logger(__name__)

# ── SCIENTIFIC RATIONALE ──────────────────────────────────
# Hotspots are identified not just by absolute numbers, but by 
# anomalous deviation from global baselines (statistical threshold),
# momentum shifts (second derivative of incidence), and multi-variate
# clustering to separate "active but contained" vs "emerging critical" zones.
# ──────────────────────────────────────────────────────────

def identify_statistical_hotspots(df: pd.DataFrame) -> pd.DataFrame:
    """Flags countries where 7day_rolling_avg > mean + 2*std of the global distribution for that week."""
    res = df.copy()
    global_stats = res.groupby('date')['7day_rolling_avg'].agg(['mean', 'std']).reset_index()
    res = pd.merge(res, global_stats, on='date', how='left')
    res['stat_threshold_hotspot'] = res['7day_rolling_avg'] > (res['mean'] + 2 * res['std'])
    return res

def identify_accelerating_outbreaks(df: pd.DataFrame) -> pd.DataFrame:
    """
    Second derivative: diff of the diff of cases > 0 AND growth_rate > 15% 
    => "Accelerating Outbreak"
    """
    res = df.copy()
    res = res.sort_values(['country', 'date'])
    res['first_deriv'] = res.groupby('country')['7day_rolling_avg'].diff().fillna(0)
    res['second_deriv'] = res.groupby('country')['first_deriv'].diff().fillna(0)
    res['accelerating_outbreak'] = (res['second_deriv'] > 0) & (res['growth_rate'] > 0.15)
    return res

def cluster_hotspots(df: pd.DataFrame) -> pd.DataFrame:
    """
    K-Means clustering (k=4) on features:
    [risk_score, growth_rate, case_fatality_rate, vaccination_coverage]
    Label clusters: Contained, Emerging, Active, Critical
    """
    res = df.copy()
    features = ['risk_score', 'growth_rate', 'case_fatality_rate', 'people_vaccinated_per_hundred']
    
    valid_mask = res[features].notna().all(axis=1)
    df_valid = res[valid_mask].copy()
    
    if len(df_valid) > 4:
        kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
        df_valid['cluster_id'] = kmeans.fit_predict(df_valid[features])
        
        centroids = pd.DataFrame(kmeans.cluster_centers_, columns=features)
        centroids['cluster_id'] = centroids.index
        centroids = centroids.sort_values('risk_score', ascending=True).reset_index(drop=True)
        
        labels_map = {
            centroids.loc[0, 'cluster_id']: 'Contained',
            centroids.loc[1, 'cluster_id']: 'Emerging',
            centroids.loc[2, 'cluster_id']: 'Active',
            centroids.loc[3, 'cluster_id']: 'Critical'
        }
        
        df_valid['cluster_label'] = df_valid['cluster_id'].map(labels_map)
        res = pd.merge(res, df_valid[['country', 'date', 'cluster_label']], on=['country', 'date'], how='left')
    else:
        res['cluster_label'] = 'Unknown'
        
    return res

def detect_hotspots(merged_df: pd.DataFrame, risk_df: pd.DataFrame) -> pd.DataFrame:
    logger.info("Detecting Hotspots...")
    if 'risk_score' not in merged_df.columns:
        df = pd.merge(merged_df, risk_df[['country', 'date', 'risk_score']], on=['country', 'date'], how='left')
    else:
        df = merged_df.copy()
        
    df = identify_statistical_hotspots(df)
    df = identify_accelerating_outbreaks(df)
    df = cluster_hotspots(df)
    
    out_cols = ['country', 'date', 'cluster_label', 'stat_threshold_hotspot', 'accelerating_outbreak']
    final_df = df[out_cols]
    
    out_path = PROCESSED_DATA_DIR / "hotspots_weekly.csv"
    final_df.to_csv(out_path, index=False)
    logger.info(f"Saved hotspots to {out_path}")
    
    return final_df

if __name__ == "__main__":
    merged_path = PROCESSED_DATA_DIR / "merged_covid.csv"
    risk_path = PROCESSED_DATA_DIR / "risk_scores.csv"
    if merged_path.exists() and risk_path.exists():
        df_merged = pd.read_csv(merged_path)
        df_risk = pd.read_csv(risk_path)
        detect_hotspots(df_merged, df_risk)
    else:
        logger.error("Required data files not found. Run preprocessor and risk_scorer first.")
