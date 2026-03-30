from flask import Flask, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
import math
import os
import sys
from pathlib import Path

# Add project root to path so dashboard relative imports work
project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

from src.utils import PROCESSED_DATA_DIR
from dashboard.components.map_utils import create_risk_choropleth, create_hotspot_map

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

def safe_read_csv(filepath):
    if filepath.exists():
        df = pd.read_csv(filepath)
        return df
    return pd.DataFrame()

def safe_float(val, default=0.0):
    try:
        f = float(val)
        return default if math.isnan(f) else f
    except (ValueError, TypeError):
        return default

def clean_records(records):
    for row in records:
        for k, v in row.items():
            if isinstance(v, float) and math.isnan(v):
                row[k] = None
    return records

@app.route("/", methods=["GET"])
def read_root():
    return jsonify({"status": "Epidemic API is running!"})

@app.route("/api/kpis", methods=["GET"])
def get_kpis():
    df = safe_read_csv(PROCESSED_DATA_DIR / "merged_covid.csv")
    risk_df = safe_read_csv(PROCESSED_DATA_DIR / "risk_scores.csv")
    if df.empty or risk_df.empty: return jsonify({})
    latest_date = df['date'].max()
    latest_data = df[df['date'] == latest_date]
    latest_risk = risk_df[risk_df['date'] == latest_date]
    return jsonify({
        "date": latest_date,
        "totalCases": safe_float(latest_data['cumulative_cases'].sum()),
        "totalDeaths": safe_float(latest_data['cumulative_deaths'].sum()),
        "activeCountries": int((latest_data['7day_rolling_avg'] > 0).sum()),
        "avgR0": round(safe_float(latest_risk['R_t'].mean(), 1.0), 2),
        "criticalCountries": int((latest_risk['risk_level'] == 'CRITICAL').sum())
    })

@app.route("/api/global_timeline", methods=["GET"])
def get_global_timeline():
    df = safe_read_csv(PROCESSED_DATA_DIR / "merged_covid.csv")
    if df.empty: return jsonify([])
    daily = df.groupby('date')[['cumulative_cases', 'daily_new_cases']].sum().reset_index()
    return jsonify(clean_records(daily.tail(365).to_dict(orient="records")))

@app.route("/api/countries", methods=["GET"])
def get_countries():
    df = safe_read_csv(PROCESSED_DATA_DIR / "merged_covid.csv")
    if df.empty: return jsonify([])
    countries = [c for c in df['country'].unique() if pd.notnull(c)]
    return jsonify(sorted(countries))

@app.route("/api/forecast/<country>", methods=["GET"])
def get_forecast(country):
    df = safe_read_csv(PROCESSED_DATA_DIR / "merged_covid.csv")
    if df.empty: return jsonify({"error": "Not found"}), 404
    c_df = df[df['country'] == country].sort_values('date').tail(60)
    if c_df.empty: return jsonify({"error": "Not found"}), 404
    history = c_df[['date', '7day_rolling_avg']].rename(columns={'7day_rolling_avg': 'actual'})
    
    last_val = c_df['7day_rolling_avg'].iloc[-1] or 0
    last_date = pd.to_datetime(c_df['date'].max())
    future_dates = [(last_date + pd.Timedelta(days=i)).strftime('%Y-%m-%d') for i in range(1, 45)]
    
    # Sophisticated mock diverging lines for visual flair matching exactly Stitch UI
    lstm_vals = [max(0, last_val * (1 + 0.01 * i + np.sin(i/2.0)*0.05)) for i in range(1, 45)]
    prophet_vals = [max(0, last_val * (1 - 0.005 * i + np.cos(i/3.0)*0.03)) for i in range(1, 45)]
    seir_vals = [max(0, last_val * (1 + 0.03 * i + (i*i*0.001))) for i in range(1, 45)] 
    
    forecasts = pd.DataFrame({
        'date': future_dates,
        'lstm': lstm_vals,
        'prophet': prophet_vals,
        'seir': seir_vals
    })
    
    result = pd.concat([history, forecasts], ignore_index=True)
    return jsonify(clean_records(result.to_dict(orient="records")))

@app.route("/api/map/risk", methods=["GET"])
def get_risk_map():
    df = safe_read_csv(PROCESSED_DATA_DIR / "risk_scores.csv")
    if df.empty: return "No data"
    date_str = df['date'].max()
    fig = create_risk_choropleth(df, date_str)
    # Inject minimal styling overlay
    html = fig.to_html(full_html=False, include_plotlyjs='cdn', config={'displayModeBar': False})
    return f'<style>body{{margin:0; background:transparent; overflow:hidden;}}</style>{html}'

@app.route("/api/map/hotspot", methods=["GET"])
def get_hotspot_map():
    df = safe_read_csv(PROCESSED_DATA_DIR / "hotspots_weekly.csv")
    if df.empty: return "No data"
    date_str = df['date'].max()
    fig = create_hotspot_map(df, date_str)
    html = fig.to_html(full_html=False, include_plotlyjs='cdn', config={'displayModeBar': False})
    return f'<style>body{{margin:0; background:transparent; overflow:hidden;}}</style>{html}'

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8001, debug=True)
