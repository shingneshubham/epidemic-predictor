"""
LSTM Time Series Forecaster for short-term prediction.
"""
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, Input
from sklearn.metrics import mean_absolute_error, mean_squared_error
import os
from src.utils import setup_logger, MODELS_DIR

logger = setup_logger(__name__)

# ── SCIENTIFIC RATIONALE ──────────────────────────────────
# While compartmental models capture mechanics, ML models excel at finding
# non-linear associations in empirical data. Providing the LSTM with
# policy interventions (stringency) and behavior metrics alongside
# case curves bridges epidemiology with deep learning sequence modeling.
# ──────────────────────────────────────────────────────────

def create_sequences(df: pd.DataFrame, feature_cols: list, target_col: str, 
                     lookback: int = 30, forecast_horizon: int = 14):
    """
    Creates sequences of lookback length predicting forecast_horizon length.
    df must be sorted by date.
    """
    data_X = df[feature_cols].values
    data_y = df[target_col].values
    
    X, y = [], []
    for i in range(len(data_X) - lookback - forecast_horizon + 1):
        X.append(data_X[i:(i + lookback), :])
        y.append(data_y[(i + lookback):(i + lookback + forecast_horizon)])
        
    return np.array(X), np.array(y)

def build_lstm_model(input_shape: tuple, output_steps: int = 14) -> tf.keras.Model:
    """Builds a multi-step LSTM model."""
    logger.info(f"Building LSTM with input shape {input_shape} and output steps {output_steps}")
    model = Sequential([
        Input(shape=input_shape),
        LSTM(128, return_sequences=True),
        Dropout(0.2),
        LSTM(64),
        Dropout(0.2),
        Dense(32, activation='relu'),
        Dense(output_steps)
    ])
    model.compile(optimizer='adam', loss='mse', metrics=['mae'])
    return model

def train_lstm(model: tf.keras.Model, X_train: np.ndarray, y_train: np.ndarray, 
               epochs: int = 50, batch_size: int = 32, validation_split: float = 0.2):
    """Trains the LSTM model."""
    logger.info(f"Training LSTM for {epochs} epochs...")
    history = model.fit(
        X_train, y_train,
        epochs=epochs,
        batch_size=batch_size,
        validation_split=validation_split,
        verbose=1
    )
    # Save the model
    model.save(MODELS_DIR / "lstm_covid.keras") # .keras is preferred in fresh TF/Keras
    logger.info("Saved trained LSTM to models/lstm_covid.keras")
    return history

def predict_lstm(model: tf.keras.Model, recent_window: np.ndarray) -> np.ndarray:
    """Predicts next N days given recent_window of shape (1, lookback, num_features)."""
    return model.predict(recent_window, verbose=0)[0]

def evaluate_lstm(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """Evaluates the model against unscaled truths."""
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    
    y_true_safe = np.where(y_true == 0, 1, y_true)
    mape = np.mean(np.abs((y_true - y_pred) / y_true_safe)) * 100
    
    metrics = {
        'MAE': mae,
        'RMSE': rmse,
        'MAPE': mape
    }
    logger.info(f"LSTM Evaluation Metrics: {metrics}")
    return metrics
