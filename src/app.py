import streamlit as st
import pandas as pd
import plotly.express as px
import duckdb
from pathlib import Path

# Set page configuration
st.set_page_config(
    page_title="CivicPulse: City Data Explorer",
    page_icon="📊",
    layout="wide"
)

# Title and description
st.title("CivicPulse: City Data Explorer")
st.markdown("""
An interactive dashboard for exploring public datasets on air quality, weather, and transport indicators.
""")

# Load sample data
DATA_DIR = Path("data")

@st.cache_data
def load_air_quality():
    df = pd.read_csv(DATA_DIR / "air_quality_sample.csv")
    # Normalize date column
    df['date'] = pd.to_datetime(df['date'])
    return df

@st.cache_data
def load_weather():
    df = pd.read_csv(DATA_DIR / "weather_sample.csv")
    df['date'] = pd.to_datetime(df['date'])
    return df

@st.cache_data
def load_transport():
    df = pd.read_csv(DATA_DIR / "transport_sample.csv")
    df['date'] = pd.to_datetime(df['date'])
    return df

# Load data
try:
    air_df = load_air_quality()
    weather_df = load_weather()
    transport_df = load_transport()
except FileNotFoundError as e:
    st.error(f"Sample data not found: {e}. Please ensure the data directory contains the sample CSV files.")
    st.stop()

# Sidebar for filters
st.sidebar.header("Filters")

# Date range filter
min_date = min(air_df['date'].min(), weather_df['date'].min(), transport_df['date'].min())
max_date = max(air_df['date'].max(), weather_df['date'].max(), transport_df['date'].max())

date_range = st.sidebar.date_input(
    "Select date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

if len(date_range) == 2:
    start_date, end_date = date_range
    # Filter dataframes
    air_df = air_df[(air_df['date'] >= pd.Timestamp(start_date)) & (air_df['date'] <= pd.Timestamp(end_date))]
    weather_df = weather_df[(weather_df['date'] >= pd.Timestamp(start_date)) & (weather_df['date'] <= pd.Timestamp(end_date))]
    transport_df = transport_df[(transport_df['date'] >= pd.Timestamp(start_date)) & (transport_df['date'] <= pd.Timestamp(end_date))]

# Tabs for different data categories
tab1, tab2, tab3 = st.tabs(["Air Quality", "Weather", "Transport"])

with tab1:
    st.header("Air Quality Trends")
    if not air_df.empty:
        # Example: Plot AQI over time for a selected city
        if 'city' in air_df.columns and 'aqi' in air_df.columns:
            cities = air_df['city'].unique()
            selected_city = st.selectbox("Select City", cities, key="air_city")
            city_data = air_df[air_df['city'] == selected_city]
            fig = px.line(city_data, x='date', y='aqi', title=f"AQI Trend in {selected_city}")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("Required columns (city, aqi) not found in air quality data.")
            st.dataframe(air_df.head())
    else:
        st.warning("No air quality data available for the selected date range.")

with tab2:
    st.header("Weather Trends")
    if not weather_df.empty:
        if 'city' in weather_df.columns and 'temperature' in weather_df.columns:
            cities = weather_df['city'].unique()
            selected_city = st.selectbox("Select City", cities, key="weather_city")
            city_data = weather_df[weather_df['city'] == selected_city]
            fig = px.line(city_data, x='date', y='temperature', title=f"Temperature Trend in {selected_city}")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("Required columns (city, temperature) not found in weather data.")
            st.dataframe(weather_df.head())
    else:
        st.warning("No weather data available for the selected date range.")

with tab3:
    st.header("Transport Trends")
    if not transport_df.empty:
        if 'city' in transport_df.columns and 'volume' in transport_df.columns:
            cities = transport_df['city'].unique()
            selected_city = st.selectbox("Select City", cities, key="transport_city")
            city_data = transport_df[transport_df['city'] == selected_city]
            fig = px.line(city_data, x='date', y='volume', title=f"Transport Volume Trend in {selected_city}")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("Required columns (city, volume) not found in transport data.")
            st.dataframe(transport_df.head())
    else:
        st.warning("No transport data available for the selected date range.")

# Data quality panel
st.sidebar.header("Data Quality")
st.sidebar.subheader("Air Quality")
st.sidebar.write(f"Records: {len(air_df)}")
st.sidebar.subheader("Weather")
st.sidebar.write(f"Records: {len(weather_df)}")
st.sidebar.subheader("Transport")
st.sidebar.write(f"Records: {len(transport_df)}")

# Download buttons
st.sidebar.header("Download Data")
st.sidebar.download_button(
    label="Download Air Quality Data",
    data=air_df.to_csv(index=False).encode('utf-8'),
    file_name='air_quality_filtered.csv',
    mime='text/csv'
)
st.sidebar.download_button(
    label="Download Weather Data",
    data=weather_df.to_csv(index=False).encode('utf-8'),
    file_name='weather_filtered.csv',
    mime='text/csv'
)
st.sidebar.download_button(
    label="Download Transport Data",
    data=transport_df.to_csv(index=False).encode('utf-8'),
    file_name='transport_filtered.csv',
    mime='text/csv'
)