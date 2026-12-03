"""Streamlit entry point for the CivicPulse offline civic-data explorer."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.analytics import (
    analysis_report,
    available_cities,
    city_locations,
    city_metric_comparison,
    combined_csv,
    filter_datasets,
    load_demo_datasets,
    quality_summary,
)


st.set_page_config(page_title="CivicPulse | City Data Intelligence", page_icon="🏙️", layout="wide")
st.markdown(
    """<style>
    .block-container {max-width: 1450px; padding-top: 2.2rem; padding-bottom: 3rem;}
    h1 {letter-spacing: -0.04em; font-weight: 750;}
    [data-testid="stMetric"] {background: #f7f9fc; border: 1px solid #e7edf5; border-radius: 16px; padding: 14px 16px;}
    [data-testid="stMetricValue"] {color: #14213d;}
    </style>""",
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def get_demo_data() -> dict[str, pd.DataFrame]:
    """Cache local loading; it never needs a network connection."""
    return load_demo_datasets()


def metric_card(label: str, value: float | None, description: str) -> None:
    """Render a consistent summary card with an accessible definition."""
    if value is None or pd.isna(value):
        rendered = "—"
    elif isinstance(value, float):
        rendered = f"{value:,.1f}"
    else:
        rendered = f"{value:,}"
    st.metric(label, rendered, help=description)


datasets = get_demo_data()
cities = available_cities(datasets)
min_date = min(frame["date"].min() for frame in datasets.values()).date()
max_date = max(frame["date"].max() for frame in datasets.values()).date()

st.title("CivicPulse")
st.caption("City data intelligence explorer · offline-first demonstration")
st.warning(
    "Demo mode: every observation below is synthetic data created for product demonstration. "
    "It is not a real-world measurement and must not be used for civic, health, or operational decisions.",
    icon="⚠️",
)

with st.sidebar:
    st.header("Explore data")
    selected_cities = st.multiselect("Cities", cities, default=cities)
    selected_dates = st.date_input("Observation date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
    st.divider()
    st.caption("Data origin: bundled synthetic demo data · works without credentials or network access.")

if not isinstance(selected_dates, (tuple, list)) or len(selected_dates) != 2:
    st.info("Choose a start and end date to explore the dashboard.")
    st.stop()

filtered = filter_datasets(datasets, selected_cities, pd.Timestamp(selected_dates[0]), pd.Timestamp(selected_dates[1]))
if all(frame.empty for frame in filtered.values()):
    st.info("No records match these filters. Expand the date range or select at least one city.")
    st.stop()

air, weather, transport = filtered["air_quality"], filtered["weather"], filtered["transport"]
comparison = city_metric_comparison(filtered)

summary_columns = st.columns(4)
with summary_columns[0]:
    metric_card("Mean AQI", air["aqi"].mean() if not air.empty else None, "Synthetic Air Quality Index demonstration metric")
with summary_columns[1]:
    metric_card("Mean PM2.5", air["value"].mean() if not air.empty else None, "Synthetic PM2.5 mass concentration in µg/m³")
with summary_columns[2]:
    metric_card("Mean temperature", weather["temperature"].mean() if not weather.empty else None, "Synthetic temperature in degrees Fahrenheit")
with summary_columns[3]:
    metric_card("Mean ridership", transport["volume"].mean() if not transport.empty else None, "Synthetic daily transit rider count")

tab_trends, tab_compare, tab_map, tab_quality, tab_sources = st.tabs(
    ["Trends", "Compare cities", "Geography", "Data quality", "Sources & exports"]
)

with tab_trends:
    st.subheader("Historical trends")
    metric = st.selectbox("Metric", ["AQI", "PM2.5", "Temperature", "Ridership"], key="trend_metric")
    metric_config = {
        "AQI": (air, "aqi", "AQI"),
        "PM2.5": (air, "value", "PM2.5 (µg/m³)"),
        "Temperature": (weather, "temperature", "Temperature (°F)"),
        "Ridership": (transport, "volume", "Daily riders"),
    }
    frame, column, label = metric_config[metric]
    if frame.empty:
        st.info("No observations are available for this metric and filter selection.")
    else:
        chart = px.line(frame, x="date", y=column, color="city", markers=True, labels={column: label, "date": "Observation date"})
        chart.update_layout(legend_title_text="City", margin={"l": 10, "r": 10, "t": 30, "b": 10})
        st.plotly_chart(chart, use_container_width=True)
        st.caption("Descriptive trend only; this synthetic demonstration data does not support causal conclusions.")

with tab_compare:
    st.subheader("Side-by-side city comparison")
    if comparison.empty:
        st.info("No city-level summaries are available for the selected filters.")
    else:
        display = comparison.rename(columns={"avg_aqi": "Mean AQI", "avg_pm25_ug_m3": "Mean PM2.5 (µg/m³)", "avg_temperature_f": "Mean temperature (°F)", "avg_humidity_pct": "Mean humidity (%)", "avg_daily_ridership": "Mean daily riders"})
        st.dataframe(display, use_container_width=True, hide_index=True)
        comparison_metric = st.selectbox("Comparison metric", ["avg_aqi", "avg_pm25_ug_m3", "avg_temperature_f", "avg_daily_ridership"], format_func=lambda key: {"avg_aqi": "Mean AQI", "avg_pm25_ug_m3": "Mean PM2.5 (µg/m³)", "avg_temperature_f": "Mean temperature (°F)", "avg_daily_ridership": "Mean daily riders"}[key])
        bar = px.bar(comparison, x="city", y=comparison_metric, color="city", text_auto=".3s")
        bar.update_layout(showlegend=False, margin={"l": 10, "r": 10, "t": 30, "b": 10})
        st.plotly_chart(bar, use_container_width=True)

with tab_map:
    st.subheader("Geographic comparison")
    map_frame = comparison.merge(city_locations(), on=["city", "state"], how="inner")
    if map_frame.empty:
        st.info("No city centroids are available for the active selection.")
    else:
        map_metric = st.selectbox("Map marker size", ["avg_aqi", "avg_daily_ridership"], format_func=lambda key: "Mean AQI" if key == "avg_aqi" else "Mean daily riders")
        geo = px.scatter_map(map_frame, lat="lat", lon="lon", size=map_metric, color="city", hover_name="city", hover_data={"state": True, "avg_aqi": ":.1f", "avg_daily_ridership": ":.0f", "lat": False, "lon": False}, zoom=2.5, height=520)
        geo.update_layout(map_style="open-street-map", margin={"l": 0, "r": 0, "t": 0, "b": 0})
        st.plotly_chart(geo, use_container_width=True)
        st.caption("Markers use city centroids solely for demonstration; they are not sensor locations.")

with tab_quality:
    st.subheader("Data quality indicators")
    st.dataframe(quality_summary(filtered), use_container_width=True, hide_index=True)
    with st.expander("Inspect filtered observations"):
        dataset_name = st.selectbox("Dataset", list(filtered), key="quality_dataset")
        st.dataframe(filtered[dataset_name], use_container_width=True, hide_index=True)

with tab_sources:
    st.subheader("Provenance and exports")
    st.markdown("**Current mode:** synthetic offline demo. Every bundled record is labelled `synthetic_demo`. Live connectors are available for [EPA AQS](https://www.epa.gov/aqs) and [NOAA CDO](https://www.ncei.noaa.gov/cdo-web/), but are not invoked in demo mode.")
    report = analysis_report(filtered, comparison)
    export_columns = st.columns(2)
    with export_columns[0]:
        st.download_button("Download filtered CSV", combined_csv(filtered), "civicpulse-filtered-observations.csv", "text/csv")
    with export_columns[1]:
        st.download_button("Download analysis report", report, "civicpulse-analysis-summary.md", "text/markdown")
    with st.expander("Metric definitions and limitations"):
        st.markdown("- **AQI:** a synthetic demonstration index, not an official EPA AQI value.\n- **PM2.5:** synthetic mass concentration in µg/m³.\n- **Temperature:** synthetic Fahrenheit observation.\n- **Ridership:** synthetic daily rider count.\n- The dashboard supports descriptive exploration only and makes no causal claims.")
