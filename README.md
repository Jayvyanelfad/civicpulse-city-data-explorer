# CivicPulse: City Data Explorer

An interactive dashboard for exploring public datasets on air quality, weather, and transport indicators.

## Features

- Configurable data ingestion pipeline for public datasets/APIs
- Interactive trend charts, geographic comparisons, and date filters
- Data quality panel showing validation results
- CSV download and reproducible analysis outputs
- Docker support for easy deployment
- Automated tests for data ingestion and transformations

## Getting Started

### Prerequisites

- Python 3.8+
- Docker (optional)

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/civicpulse-city-data-explorer.git
   cd civicpulse-city-data-explorer
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the Streamlit app:
   ```bash
   streamlit run src/app.py
   ```

### Sample Data

The repository includes sample datasets in the `data/` directory to allow the application to run without external API credentials.

## Data Sources

- Air Quality: [EPA Air Quality System (AQS)](https://www.epa.gov/aqs) (sample data included)
- Weather: [NOAA Climate Data Online](https://www.ncei.noaa.gov/cdo-web/) (sample data included)
- Transport: [USDOT Bureau of Transportation Statistics](https://www.bts.gov/) (sample data included)

See [DATA_SOURCES.md](DATA_SOURCES.md) for detailed information about data sources, licensing, and attribution requirements.

## Licensing

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on our code of conduct and the process for submitting pull requests.

## Contact

For questions or feedback, please open an issue on GitHub.
