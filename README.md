# CivicPulse — City Data Intelligence Explorer

CivicPulse is an offline-first Streamlit dashboard for exploring city-level air-quality, weather, and transit indicators. It combines Pandas, DuckDB, Plotly, and Streamlit into a reproducible civic-data workflow.

> **Important:** The bundled datasets are synthetic demonstration data. They are clearly labelled in the interface and exports, and must not be presented as official observations or used for civic, health, or operational decisions.

## What it delivers

- Responsive dashboard with city and date filters.
- Historical air-quality, weather, and ridership charts.
- DuckDB-powered side-by-side city summaries.
- Geographic comparisons using city centroids (not sensor locations).
- Data-quality indicators for missing values and duplicates.
- Filtered CSV and Markdown analysis-report exports.
- Offline demo mode with no API key or network dependency.
- Reusable CSV/JSON ingestion, schema validation, normalization, provenance, and duplicate handling.
- Credential-based connectors for EPA AQS and NOAA CDO, with mocked offline tests.

## Quick start

```bash
git clone https://github.com/Jayvyanelfad/civicpulse-city-data-explorer.git
cd civicpulse-city-data-explorer
python -m venv .venv
.venv\\Scripts\\activate  # Windows PowerShell
pip install -r requirements.txt
python -m streamlit run src/app.py
```

Open `http://localhost:8501`. The dashboard starts in offline synthetic-demo mode.

## Quality checks

```bash
python -m pytest tests/ -v
ruff check src tests
```

## Docker

```bash
docker compose up --build
```

The application is available at `http://localhost:8501`; the image includes a Streamlit health check.

## Live public-data connectors

Copy `.env.example` to `.env` and supply only the credentials you need:

- `EPA_AQS_EMAIL` and `EPA_AQS_KEY` for [EPA AQS](https://aqs.epa.gov/aqsweb/documents/data_api.html).
- `NOAA_CDO_TOKEN` for [NOAA Climate Data Online](https://www.ncei.noaa.gov/cdo-web/webservices/v2).

The connectors include timeout/error handling, response validation, provenance metadata, and mocked tests. The interactive dashboard intentionally remains offline-demo-first until a source-specific location and time query is configured; it will never silently blend live and synthetic data.

## Data model and limitations

The synthetic demo includes daily observations for Chicago, Los Angeles, and New York. Definitions and attribution are in [DATA_SOURCES.md](DATA_SOURCES.md); design decisions are in [ARCHITECTURE.md](ARCHITECTURE.md). City map markers represent general centroids only. CivicPulse reports descriptive summaries; it does not make causal claims about pollution, weather, transportation, or health.

## Project operations

- CI runs pytest and Ruff on pushes and pull requests.
- `DEVELOPMENT_STATUS.md` documents delivery state and verification.
- `ROADMAP.md` records completed milestones and next work.
- The project is MIT licensed; synthetic sample data is CC0 as described in `DATA_SOURCES.md`.
