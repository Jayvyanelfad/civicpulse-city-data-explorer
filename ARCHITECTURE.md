# CivicPulse Architecture

## Overview
CivicPulse is an interactive public-data explorer designed to help users understand city conditions and trends through air quality, weather, and transport indicators. The application follows a modular architecture that separates concerns between data ingestion, storage, processing, and visualization.

## High-Level Components

### 1. Data Ingestion Layer
- **Purpose**: Fetch and normalize data from various public sources
- **Components**:
  - Configurable connectors for different APIs/formats
  - Data validation and schema enforcement
  - Error handling and logging mechanisms
  - Duplicate detection and data quality checks

### 2. Storage Layer
- **Purpose**: Efficiently store and query processed data
- **Technology**: DuckDB (embedded analytical database)
- **Features**:
  - Columnar storage for efficient analytics
  - SQL interface for complex queries
  - Automatic optimization of analytical workloads

### 3. Processing Layer
- **Purpose**: Transform raw data into analysis-ready formats
- **Components**:
  - Date normalization and timezone handling
  - Geographic identifier standardization
  - Unit conversion and normalization
  - Missing value imputation strategies

### 4. Visualization Layer
- **Purpose**: Present data insights through interactive charts and maps
- **Technology**: Streamlit + Plotly
- **Components**:
  - Interactive trend charts
  - Geographic comparisons
  - Date range filters
  - Data quality panels

### 5. Presentation Layer
- **Purpose**: Provide user interface for data exploration
- **Technology**: Streamlit
- **Features**:
  - Responsive web interface
  - Sidebar controls for filtering
  - Tabbed interface for different data categories
  - Download capabilities for filtered data

## Data Flow

1. **Ingestion**: Public datasets are fetched via configurable connectors
2. **Validation**: Data is validated against predefined schemas
3. **Normalization**: Dates, geographic IDs, and units are standardized
4. **Storage**: Processed data is stored in DuckDB for efficient querying
5. **Visualization**: Streamlit queries the data and renders interactive charts
6. **Interaction**: Users filter and explore data through the web interface

## Technology Stack

- **Language**: Python 3.9+
- **Framework**: Streamlit for web interface
- **Data Processing**: Pandas for data manipulation
- **Storage**: DuckDB for efficient analytics
- **Visualization**: Plotly for interactive charts
- **Testing**: Pytest for unit and integration tests
- **Deployment**: Docker for containerization
- **CI/CD**: GitHub Actions for automated testing

## Design Decisions

### Why Streamlit?
- Rapid development of data applications
- Built-in support for interactive widgets
- Easy deployment and sharing
- Minimal frontend expertise required

### Why DuckDB?
- Embedded analytical database optimized for OLAP workloads
- SQL interface familiar to data analysts
- Columnar storage for efficient aggregations
- Zero-configuration deployment

### Why Plotly?
- Interactive, publication-quality charts
- Wide variety of chart types supported
- Good integration with Pandas/DataFrames
- Responsive and mobile-friendly

## Extensibility

### Adding New Data Sources
1. Create a new connector class in the ingestion layer
2. Define the schema for the new dataset
3. Implement validation and normalization logic
4. Add configuration options for API credentials/endpoints
5. Update the data loading functions in the main application

### Adding New Visualization Types
1. Create new chart functions using Plotly
2. Add corresponding controls in the Streamlit sidebar
3. Update the tab structure if needed for categorization
4. Ensure compatibility with existing filtering mechanisms

## Security Considerations

- No authentication implemented (intended for public data exploration)
- API credentials should be stored in environment variables
- Input validation prevents injection attacks
- Docker container runs as non-root user (when properly configured)

## Performance Considerations

- DuckDB provides excellent performance for analytical queries
- Streamlit caching (@st_cache_data) reduces redundant computations
- Sample data size kept small for demo purposes
- Production deployment would benefit from connection pooling and caching layers
