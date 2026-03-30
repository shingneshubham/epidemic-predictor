# 🦠 Epidemic Spread Prediction & Visualization System
**Hackathon Track C · III · Epidemiology + AI**

A comprehensive, production-ready pipeline combining mechanistic epidemiological models (SEIR) and deep learning (LSTM) to forecast outbreak trajectories and detect global hotspots.

### Dashboard Previews
![Global Overview](assets/screenshot_overview.png)

![Country Forecast](assets/screenshot_forecast.png)

## Architecture
```mermaid
graph TD;
    RawData[(Raw JHU & OWID Data)] --> DataLoader(Data Loader);
    DataLoader --> MergedData(Merged Dataset);
    MergedData --> Preprocessor(Preprocessor & Feature Eng);
    Preprocessor --> ML[Models: SEIR, LSTM, Prophet];
    Preprocessor --> Risk[Risk Scorer];
    Preprocessor --> Cluster[Hotspot Detector];
    ML --> Dash(Streamlit Dashboard);
    Risk --> Dash;
    Cluster --> Dash;
```

## Setup Instructions
```bash
git clone <repo_url> epidemic-predictor
cd epidemic-predictor
pip install -r requirements.txt

# Run Pipeline
python src/data_loader.py
python src/preprocessor.py
python src/risk_scorer.py
python src/hotspot_detector.py

# Launch Dashboard
streamlit run dashboard/app.py
```

## Dataset Strategy
- **JHU COVID-19 Time Series**: Base truth for cumulative cases and deaths.
- **Our World in Data (OWID)**: Enriches JHU with vital metadata (vaccinations, stringency index, ICU patients).

## Key Features
1. **SEIR Modeling**: Biologically grounded compartmental modeling.
2. **Deep Learning**: LSTM multivariate lookback for intervention impacts.
3. **Hotspot Clustering**: Geospatial detection of accelerating threat zones.

## Future Improvements
- Include mobility data from Google/Apple Mobility Reports.
- Real-time hospital bed API integration.
- Reinforcement Learning to optimize stringency measures.

## Team
Senior Full-Stack ML Engineer
