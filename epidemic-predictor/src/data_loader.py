"""
Dataset ingestion and merging module.
"""
import os
import requests
import pandas as pd
from pathlib import Path
from src.utils import setup_logger, RAW_DATA_DIR, ensure_dirs

logger = setup_logger(__name__)

# Constants
JHU_BASE_URL = "https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/csse_covid_19_data/csse_covid_19_time_series/"
JHU_CONFIRMED = JHU_BASE_URL + "time_series_covid19_confirmed_global.csv"
JHU_DEATHS = JHU_BASE_URL + "time_series_covid19_deaths_global.csv"
OWID_URL = "https://raw.githubusercontent.com/owid/covid-19-data/master/public/data/owid-covid-data.csv"

# ── SCIENTIFIC RATIONALE ──────────────────────────────────
# Accurate case reporting requires merging granular reporting
# (JHU) with external metadata (OWID: testing, mobility, vaccination).
# By joining these, we form a holistic, multivariable dataset.
# ──────────────────────────────────────────────────────────

def download_file(url: str, dest_path: Path):
    """Downloads a file from a URL to a destination path."""
    logger.info(f"Downloading {url} to {dest_path}")
    response = requests.get(url, stream=True)
    response.raise_for_status()
    with open(dest_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

def download_datasets():
    """Downloads JHU and OWID datasets programmatically."""
    ensure_dirs()
    download_file(JHU_CONFIRMED, RAW_DATA_DIR / "time_series_covid19_confirmed_global.csv")
    download_file(JHU_DEATHS, RAW_DATA_DIR / "time_series_covid19_deaths_global.csv")
    download_file(OWID_URL, RAW_DATA_DIR / "owid-covid-data.csv")
    logger.info("Downloads completed.")

def melt_jhu(df: pd.DataFrame, value_name: str) -> pd.DataFrame:
    """Melts JHU wide-format data into long-format (country, date, value)."""
    # Group by Country/Region to aggregate provinces/states
    df = df.drop(columns=['Province/State', 'Lat', 'Long']).groupby('Country/Region').sum().reset_index()
    
    # Melt dates
    id_vars = ['Country/Region']
    value_vars = [col for col in df.columns if col not in id_vars]
    df_long = pd.melt(df, id_vars=id_vars, value_vars=value_vars, var_name='date', value_name=value_name)
    df_long['date'] = pd.to_datetime(df_long['date'])
    df_long = df_long.rename(columns={'Country/Region': 'country'})
    return df_long

def load_and_merge_data() -> pd.DataFrame:
    """Loads raw data, melts JHU, and merges JHU with OWID data."""
    logger.info("Loading Raw JHU Data...")
    jhu_c = pd.read_csv(RAW_DATA_DIR / "time_series_covid19_confirmed_global.csv")
    jhu_d = pd.read_csv(RAW_DATA_DIR / "time_series_covid19_deaths_global.csv")
    
    jhu_c_long = melt_jhu(jhu_c, 'cumulative_cases')
    jhu_d_long = melt_jhu(jhu_d, 'cumulative_deaths')
    
    jhu_merged = pd.merge(jhu_c_long, jhu_d_long, on=['country', 'date'], how='inner')
    
    logger.info("Loading Raw OWID Data...")
    owid = pd.read_csv(RAW_DATA_DIR / "owid-covid-data.csv")
    owid['date'] = pd.to_datetime(owid['date'])
    
    # Select cols from OWID
    owid_cols = ['location', 'date', 'new_cases', 'new_deaths', 'reproduction_rate',
                 'icu_patients', 'hosp_patients', 'total_vaccinations',
                 'people_vaccinated_per_hundred', 'stringency_index',
                 'population_density', 'median_age', 'gdp_per_capita',
                 'extreme_poverty', 'cardiovasc_death_rate', 'diabetes_prevalence',
                 'human_development_index', 'population']
                 
    owid_subset = owid[[c for c in owid_cols if c in owid.columns]].copy()
    owid_subset = owid_subset.rename(columns={'location': 'country'})
    
    # Basic fuzzy matching mappings for common country name differences
    country_mapping = {
        'US': 'United States',
        'Korea, South': 'South Korea',
        'Taiwan*': 'Taiwan',
        'Congo (Kinshasa)': 'Democratic Republic of Congo',
        'Congo (Brazzaville)': 'Congo'
    }
    jhu_merged['country'] = jhu_merged['country'].replace(country_mapping)
    
    logger.info("Merging JHU and OWID...")
    # Merge JHU + OWID
    merged_data = pd.merge(jhu_merged, owid_subset, on=['country', 'date'], how='left')
    
    return merged_data

# For running standalone
if __name__ == "__main__":
    download_datasets()
    df = load_and_merge_data()
    df.to_csv(RAW_DATA_DIR / "merged_intermediate.csv", index=False)
    logger.info("Saved merged_intermediate.csv")
