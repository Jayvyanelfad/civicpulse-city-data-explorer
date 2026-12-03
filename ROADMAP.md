# CivicPulse Roadmap

## Completed milestones

### 1. Application foundation
- Streamlit application, dependencies, local startup path, smoke-testable container, and project documentation.

### 2. Demo data and validation
- Clearly labelled compact synthetic datasets, date parsing, normalization, missing-value and duplicate reporting, and offline demo workflow.

### 3. Reusable ingestion
- Configurable CSV/JSON ingestion, schema/type validation, reproducible transformations, provenance metadata, and error reporting.

### 4. Public-data connectors
- Credential-based EPA AQS, NOAA CDO, and USDOT BTS connector implementations with timeouts, defensive parsing, provenance, and network-free mocked tests.

### 5. Civic intelligence dashboard
- City/date filters, trend charts, city comparisons, map view, metric summaries, data-quality indicators, provenance explanation, and downloadable CSV/Markdown exports.

### 6. Production-minded finish
- Expanded tests, Ruff linting, GitHub Actions CI, Docker healthcheck, secure environment template, licensing/attribution, architecture, and deployment documentation.

## Deliberate limitations

- Bundled data is synthetic and visibly labelled as such.
- Map markers are city centroids, not observation locations.
- The product makes descriptive comparisons only; it does not infer causal effects.

## Future enhancements

- Add user-configurable live-source queries after source credentials and scope are supplied.
- Add validated monitoring-station geographies for live data.
- Add larger licensed datasets and scheduled ingestion for production deployments.
