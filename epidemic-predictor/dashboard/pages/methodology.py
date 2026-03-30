"""
Methodology & Insights Page
"""
import streamlit as st
from pathlib import Path

st.title("📚 Methodology & Insights")

st.markdown("""
### 1. SEIR Compartmental Model
The SEIR model captures the biological reality of COVID-19's incubation period.

**Parameters**:
- $S$: Susceptible 
- $E$: Exposed (infected but not yet infectious)
- $I$: Infectious
- $R$: Recovered/Removed
- $\beta$: Transmission rate
- $\gamma$: Recovery rate ($1/D$ where $D$ is infection duration)
- $\sigma$: Incubation rate ($1/D_{inc}$ where $D_{inc}$ is incubation length)

**Formula**:
$$ \frac{dS}{dt} = -\frac{\beta S I}{N} $$
$$ \frac{dE}{dt} = \frac{\beta S I}{N} - \sigma E $$
$$ \frac{dI}{dt} = \sigma E - \gamma I $$
$$ \frac{dR}{dt} = \gamma I $$

### 2. LSTM Time Series Forecaster
A Deep Learning approach utilizing a 30-day lookback window across multiple features (cases, stringency, vaccination). By using Dropout layers and multi-step dense outputs, it learns non-linear impacts of human interventions on transmission.

### 3. Facebook Prophet
An additive regression model that decomposes time series into analytical trend and seasonalities. External regressors (Oxford Stringency Index, Vaccination Rates) anchor the forecast to policy realities.

### 4. Outbreak Risk Scoring
A composite index scaling 0-100:
- Growth Rate (30%)
- $R_t$ (25%)
- 14-day Doubling Time (20%)
- ICU Capacity Proxy (15%)
- Vaccination Shield (10%)

### 5. Geospatial Hotspot Detection
Uses KMeans clustering (k=4) to separate regions into biologically meaningful categories: **Contained, Emerging, Active, Critical**. An acceleration flag detects second-derivative positive growth (>15%).

---
### Key Insights from Dataset
- **Non-linear Policy Impact**: Stringency measures show diminished returns after threshold levels due to pandemic fatigue.
- **Top Risk Countries**: High $R_0$ combined with low healthcare capacity proxy yields the highest risk scores.
- **Vaccination Decoupling**: High vaccination rates successfully decouple case incidence from mortality (CFR crashes).
""")
