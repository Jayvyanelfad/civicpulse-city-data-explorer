# Data Sources and Attribution

CivicPulse uses sample data designed to resemble real-world public datasets. The actual data in this repository is synthetic and created for demonstration purposes only.

## Sample Data Description

The sample datasets included in this project are:

### Air Quality Data
- **Description**: Synthetic air quality measurements showing PM2.5 concentrations and Air Quality Index (AQI) values for three major US cities
- **Columns**: date, city, state, parameter, unit, value, aqi
- **Time Range**: 4 days of daily measurements
- **Cities**: New York, Los Angeles, Chicago

### Weather Data
- **Description**: Synthetic weather measurements including temperature, humidity, pressure, and wind speed
- **Columns**: date, city, state, temperature, humidity, pressure, wind_speed
- **Time Range**: 4 days of daily measurements
- **Cities**: New York, Los Angeles, Chicago

### Transport Data
- **Description**: Synthetic public transportation ridership data
- **Columns**: date, city, state, mode, volume, unit
- **Time Range**: 4 days of daily measurements
- **Cities**: New York, Los Angeles, Chicago
- **Transport Modes**: Subway, Bus

## Real-World Data Sources

For production use, CivicPulse is designed to connect to the following public data sources:

### Air Quality
- **EPA Air Quality System (AQS)**: https://www.epa.gov/aqs
  - Provides real-time and historical air quality data
  - Free access with API key registration
  - Data includes criteria pollutants, meteorological data, and more

### Weather
- **NOAA Climate Data Online (CDO)**: https://www.ncei.noaa.gov/cdo-web/
  - Comprehensive weather and climate data
  - Free access to historical data
  - Includes temperature, precipitation, wind, and more

### Transport
- **USDOT Bureau of Transportation Statistics (BTS)**: https://www.bts.gov/
  - Transportation statistics and data
  - Public transit ridership data
  - Freight and passenger travel statistics

## Licensing

### Sample Data License
The sample data included in this repository is licensed under the Creative Commons Zero (CC0) 1.0 Universal license, meaning it is dedicated to the public domain.

### Real-World Data Licenses
When connecting to real-world data sources, please refer to their respective licensing terms:

- **EPA AQS Data**: Public domain (U.S. Government work)
- **NOAA CDO Data**: Public domain (U.S. Government work)
- **USDOT BTS Data**: Public domain (U.S. Government work)

## Attribution

If you use data from these sources in your work, please provide appropriate attribution:

### EPA Air Quality System
"Data sourced from the U.S. Environmental Protection Agency's Air Quality System (AQS)"

### NOAA Climate Data Online
"Data sourced from the National Oceanic and Atmospheric Administration's Climate Data Online (CDO)"

### USDOT Bureau of Transportation Statistics
"Data sourced from the U.S. Department of Transportation's Bureau of Transportation Statistics (BTS)"

## Disclaimer

The sample data in this repository is synthetic and does not represent actual measurements. For real-world analysis, please connect to the official data sources listed above and follow their usage guidelines and attribution requirements.