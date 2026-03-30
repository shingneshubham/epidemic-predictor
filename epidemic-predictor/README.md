<div align="center">

# 🦠 Epidemic Predictor: AI-Powered Disease Forecasting
**Track C · III · Epidemiology + AI**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![React](https://img.shields.io/badge/React-19.2-61DAFB.svg?logo=react&logoColor=white)](https://reactjs.org/)
[![Flask](https://img.shields.io/badge/Flask-API-black.svg?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-CSS-38B2AC.svg?logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)

*A comprehensive, production-ready pipeline combining mechanistic epidemiological models (SEIR) and deep learning (LSTM) to forecast outbreak trajectories and detect global hotspots.*

</div>

---

## 📌 About the Project

The Epidemic Spread Prediction & Visualization System is a robust, full-stack application designed to proactively identify and model the trajectory of infectious diseases globally. By leveraging historical epidemiological data alongside modern machine learning architectures and mathematical disease modeling, this platform empowers healthcare organizations and policymakers with predictive insights.

**Real-world Use Case:** Real-time monitoring of disease acceleration regions (hotspots) and assessing the predictive trajectory of cases up to 60 days into the future. 

---

## ✨ Key Features

- **🌐 Interactive Dashboard:** A premium, cyberpunk-themed React UI offering seamless geospatial rendering and time-series charting.
- **📈 Multi-Model Forecasting:** Uses **SEIR Compartmental Modeling**, **LSTM Deep Learning Networks**, and **Facebook Prophet** frameworks to project epidemiological curves.
- **🗺️ Geospatial Hotspot Detection:** Advanced clustering algorithms isolate accelerating geographic threat zones week-over-week.
- **⚠️ Composite Risk Scoring:** Automatically evaluates real-time data against dynamically calculated stringency indices and moving reproduction numbers.
- **🔄 Automated Data Pipeline:** Effortlessly merges and sanitizes complex raw streams from JHU CSSE and Our World in Data (OWID).

---

## 🛠 Tech Stack

| Category | Technologies |
| --- | --- |
| **Frontend UI** | React (Vite), TailwindCSS, Recharts, Framer Motion, Lucide Icons |
| **Backend API** | Python, Flask, Flask-CORS |
| **Data Science** | Pandas, NumPy, Plotly (Choropleths) |
| **Modeling Core** | SEIR Mathematical Models, LSTM (Deep Learning), Prophet |

---

## 📊 Dashboard Previews

<div align="center">
  <img src="assets/screenshot_overview.png" alt="Global Overview Dashboard" width="800"/>
  <br/>
  <em>Global Overview: Real-time global KPIs and Outbreak Trajectories</em>
  <br/><br/>
  <img src="assets/screenshot_forecast.png" alt="Country Forecast Dashboard" width="800"/>
  <br/>
  <em>Country Forecast: Multi-Model Epidemiological Forecasting</em>
</div>

---

## 🚀 Installation & Usage

Follow these steps to deploy the application locally:

### 1. Clone the Repository
```bash
git clone https://github.com/shingneshubham/epidemic-predictor.git
cd epidemic-predictor
```

### 2. Setup the Python Backend & Data Pipeline
```bash
# Install Python dependencies
pip install -r requirements.txt

# Execute the ELT Data Pipeline
python src/data_loader.py
python src/preprocessor.py
python src/risk_scorer.py
python src/hotspot_detector.py

# Launch the Flask Server
python src/api.py
```
*The API will start running locally on `http://127.0.0.1:8001/`*

### 3. Setup the React Frontend
Open a new terminal window:
```bash
cd frontend
npm install
npm run dev
```
*The UI will launch on `http://localhost:5173/`*

---

## 📂 Project Structure

```text
epidemic-predictor/
├── assets/                 # Repository documentation imagery
├── dashboard/              # Legacy Streamlit alternative UI
├── data/
│   ├── raw/                # Unprocessed JHU and OWID datasets
│   ├── processed/          # ML-ready engineered features
├── frontend/               # React + Tailwind Dashboard source 
│   ├── public/             
│   └── src/                # React App, API aggregators, Layouts
├── models/                 # Serialized weights and scalers
├── src/                    # Backend API and Pipeline logic
│   ├── api.py              # Flask Server
│   ├── data_loader.py      # Dataset fetching & merging
│   ├── preprocessor.py     # Feature engineering & scaling
│   ├── risk_scorer.py      # Math scoring models
│   └── hotspot_detector.py # Geospatial clustering algorithms
├── README.md               # Project documentation
└── requirements.txt        # Python dependencies
```

---

## 📈 Future Improvements

- [ ] **Mobility Integration:** Include mobility data from Google/Apple Mobility Reports.
- [ ] **Hospital Capacity Tracking:** Real-time hospital bed API integration.
- [ ] **Reinforcement Learning:** Optimize stringency measures dynamically based on RL agents.
- [ ] **Dockerization:** Containerize the React App and Flask API for seamless 1-click deployments.

---

## 🤝 Contributing

Contributions are always welcome!
1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.

---

<div align="center">
  <b>Made with ❤️ by <a href="https://github.com/shingneshubham">Shubham Shingne</a></b>
</div>
