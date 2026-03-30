"""
Compartmental SEIR epidemiological model.
"""
import numpy as np
import pandas as pd
from scipy.integrate import odeint
from scipy.optimize import minimize
import matplotlib.pyplot as plt
import os
from pathlib import Path
from src.utils import setup_logger, MODELS_DIR

logger = setup_logger(__name__)

# ── SCIENTIFIC RATIONALE ──────────────────────────────────
# The SEIR (Susceptible-Exposed-Infectious-Recovered) model explicitly
# captures the biological incubation period of COVID-19, which simple SIR
# models miss. It provides grounded estimates for peak infection timing,
# R0, and herd immunity thresholds under hypothetical scenarios.
# ──────────────────────────────────────────────────────────

def seir_ode(y, t, N, beta, gamma, sigma):
    """
    Differential equations for SEIR model.
    S: Susceptible
    E: Exposed
    I: Infectious
    R: Recovered
    beta: transmission rate
    gamma: recovery rate (1/duration of infection)
    sigma: incubation rate (1/incubation period)
    """
    S, E, I, R = y
    dSdt = -beta * S * I / N
    dEdt = beta * S * I / N - sigma * E
    dIdt = sigma * E - gamma * I
    dRdt = gamma * I
    return dSdt, dEdt, dIdt, dRdt

def fit_seir(country_df: pd.DataFrame, population: int):
    """
    Fits SEIR parameters to actual observed case data.
    Assumes active infections are a fraction of cumulative cases.
    We fit beta, gamma, sigma to minimize RMSE with active/cumulative curves.
    """
    cases = country_df['cumulative_cases'].values
    if len(cases) < 14:
        raise ValueError("Not enough data to fit SEIR")
        
    t = np.arange(len(cases))
    
    # Initial conditions: 1 exposed, 1 infectious, rest susceptible
    E0, I0, R0_initial = 1, 1, 0
    S0 = population - I0 - E0 - R0_initial
    y0 = [S0, E0, I0, R0_initial]
    
    def loss(params):
        beta, gamma, sigma = params
        if beta < 0 or gamma <= 0 or sigma <= 0:
            return 1e9 # penalize invalid parameters
            
        res = odeint(seir_ode, y0, t, args=(population, beta, gamma, sigma))
        S, E, I, R = res.T
        
        # In SEIR, cumulative cases curve is approximately cases = I + R
        pred_cases = I + R
        
        # RMSE
        rmse = np.sqrt(np.mean((pred_cases - cases)**2))
        return rmse

    initial_guess = [0.5, 0.1, 0.2]
    bounds = [(0.01, 2.0), (0.01, 0.5), (0.01, 0.5)]
    
    logger.info(f"Fitting SEIR model to {len(cases)} days of data...")
    res = minimize(loss, initial_guess, bounds=bounds, method='L-BFGS-B')
    
    beta, gamma, sigma = res.x
    R0 = beta / gamma
    logger.info(f"Fitted Params - Beta: {beta:.4f}, Gamma: {gamma:.4f}, Sigma: {sigma:.4f}, R0: {R0:.4f}")
    
    return {
        'beta': beta,
        'gamma': gamma,
        'sigma': sigma,
        'R0': R0,
        'population': population,
        'rmse': res.fun
    }

def forecast_seir(params: dict, days_ahead: int = 60) -> pd.DataFrame:
    """Forecasts S, E, I, R over time."""
    beta, gamma, sigma, N = params['beta'], params['gamma'], params['sigma'], params['population']
    
    t = np.arange(days_ahead)
    E0, I0, R0_initial = 1, 1, 0
    S0 = N - I0 - E0 - R0_initial
    y0 = [S0, E0, I0, R0_initial]
    
    res = odeint(seir_ode, y0, t, args=(N, beta, gamma, sigma))
    S, E, I, R = res.T
    
    df = pd.DataFrame({
        'day': t,
        'S': S,
        'E': E,
        'I': I,
        'R': R,
        'cumulative_cases': I + R
    })
    return df

def plot_seir_fit(country: str, actual: np.ndarray, predicted: pd.DataFrame, out_path: str = None):
    """Plots actual vs predicted cases."""
    plt.figure(figsize=(10, 6))
    
    # Plot actual
    t_actual = np.arange(len(actual))
    plt.plot(t_actual, actual, 'ro', label='Actual Cases', markersize=3, alpha=0.5)
    
    # Plot predicted
    plt.plot(predicted['day'], predicted['cumulative_cases'], 'b-', label='SEIR Predicted Cases', linewidth=2)
    plt.plot(predicted['day'], predicted['I'], 'orange', '--', label='Active Infections (I)', linewidth=2)
    
    plt.title(f'SEIR Model Fit for {country}')
    plt.xlabel('Days since outbreak start')
    plt.ylabel('Cases')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    if out_path:
        plt.savefig(out_path, dpi=300, bbox_inches='tight')
        logger.info(f"Saved plot to {out_path}")
    
    return plt.gcf()
