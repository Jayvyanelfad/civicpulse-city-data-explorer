"""Tests for offline CivicPulse analytics used by the dashboard."""
import pandas as pd

from src.analytics import (
    analysis_report,
    city_metric_comparison,
    combined_csv,
    filter_datasets,
    load_demo_datasets,
    quality_summary,
)


def test_demo_data_is_explicitly_synthetic():
    datasets = load_demo_datasets()
    assert set(datasets) == {"air_quality", "weather", "transport"}
    assert all(frame["data_origin"].eq("synthetic_demo").all() for frame in datasets.values())


def test_filter_and_comparison_are_consistent():
    datasets = load_demo_datasets()
    filtered = filter_datasets(datasets, ["Chicago"], pd.Timestamp("2024-01-01"), pd.Timestamp("2024-01-02"))
    assert all(len(frame) == 2 for frame in filtered.values())
    comparison = city_metric_comparison(filtered)
    assert comparison["city"].tolist() == ["Chicago"]
    assert comparison.loc[0, "avg_aqi"] == 51.0


def test_exports_and_quality_report_are_reproducible():
    datasets = load_demo_datasets()
    comparison = city_metric_comparison(datasets)
    report = analysis_report(datasets, comparison)
    assert "synthetic demonstration data" in report
    assert "New York" in report
    assert "dataset" in combined_csv(datasets).splitlines()[0]
    assert quality_summary(datasets)["duplicate_rows"].sum() == 0
