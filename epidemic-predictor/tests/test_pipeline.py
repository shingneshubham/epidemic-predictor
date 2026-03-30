import pytest
import pandas as pd
import numpy as np
from src.preprocessor import handle_missing_values, compute_derived_columns
from src.risk_scorer import compute_risk_score

def test_derived_columns():
    df = pd.DataFrame({
        'country': ['A', 'A', 'A'],
        'date': pd.to_datetime(['2020-01-01', '2020-01-02', '2020-01-03']),
        'cumulative_cases': [100, 110, 150],
        'cumulative_deaths': [1, 1, 2]
    })
    
    res = compute_derived_columns(df)
    
    assert 'daily_new_cases' in res.columns
    assert res['daily_new_cases'].tolist() == [0.0, 10.0, 40.0]
    assert 'case_fatality_rate' in res.columns
    assert res['case_fatality_rate'].iloc[-1] == 2.0 / 150.0

def test_risk_scorer():
    df = pd.DataFrame({
        'country': ['A'],
        'date': pd.to_datetime(['2020-01-01']),
        'growth_rate': [0.5],
        'reproduction_rate': [1.2],
        '14day_doubling_time': [10],
        'icu_patients': [500],
        'population': [1000000],
        'people_vaccinated_per_hundred': [50]
    })
    
    res = compute_risk_score(df)
    assert 'risk_score' in res.columns
    assert 'risk_level' in res.columns
    assert res['risk_score'].iloc[0] > 0
    assert res['risk_score'].iloc[0] <= 100
