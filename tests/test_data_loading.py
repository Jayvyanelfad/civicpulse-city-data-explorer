import pandas as pd
import pytest
from pathlib import Path

DATA_DIR = Path("data")

def test_air_quality_data():
    df = pd.read_csv(DATA_DIR / "air_quality_sample.csv")
    assert not df.empty
    assert "date" in df.columns
    assert "city" in df.columns
    assert "aqi" in df.columns
    # Check that date can be parsed
    df['date'] = pd.to_datetime(df['date'])
    assert pd.api.types.is_datetime64_any_dtype(df['date'])

def test_weather_data():
    df = pd.read_csv(DATA_DIR / "weather_sample.csv")
    assert not df.empty
    assert "date" in df.columns
    assert "city" in df.columns
    assert "temperature" in df.columns
    df['date'] = pd.to_datetime(df['date'])
    assert pd.api.types.is_datetime64_any_dtype(df['date'])

def test_transport_data():
    df = pd.read_csv(DATA_DIR / "transport_sample.csv")
    assert not df.empty
    assert "date" in df.columns
    assert "city" in df.columns
    assert "volume" in df.columns
    df['date'] = pd.to_datetime(df['date'])
    assert pd.api.types.is_datetime64_any_dtype(df['date'])