import pandas as pd
import pytest
from src.session import DataSession

def test_session_loading_and_profile():
    df = pd.DataFrame({
        "A": [1, 2, None, 2],
        "B": [10, 20, 30, 20]
    })
    session = DataSession(df)
    profile = session.profile()
    
    assert profile.loc["A", "missing"] == 1
    assert profile.loc["B", "unique"] == 3

def test_drop_duplicates():
    df = pd.DataFrame({
        "A": [1, 1, 2],
        "B": [10, 10, 20]
    })
    session = DataSession(df)
    removed = session.drop_exact_duplicates()
    
    assert removed == 1
    assert len(session.current) == 2

def test_missing_values_strategy():
    df = pd.DataFrame({
        "A": [10.0, None, 30.0]
    })
    session = DataSession(df)
    session.handle_missing_values("A", strategy="mean")
    
    assert session.current["A"].isna().sum() == 0
    assert session.current["A"].iloc[1] == 20.0  # Mean of 10 and 30