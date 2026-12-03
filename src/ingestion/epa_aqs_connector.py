"""
EPA Air Quality System (AQS) connector for CivicPulse.
"""
import requests
import pandas as pd
from typing import Dict, List, Optional
from .base_connector import APIConnector
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class EPAAQSConnector(APIConnector):
    """Connector for EPA Air Quality System (AQS) API."""

    BASE_URL = "https://aqs.epa.gov/data/api"

    def __init__(self, email: str, key: str):
        super().__init__("EPA_AQS", self.BASE_URL)
        self.email = email
        self.key = key

    def load_data(self, parameter: str, bdate: str, edate: str,
                  state: Optional[str] = None, county: Optional[str] = None,
                  bbox: Optional[str] = None) -> pd.DataFrame:
        """
        Load data from EPA AQS API.

        Args:
            parameter: Parameter code (e.g., '44201' for PM2.5)
            bdate: Begin date in YYYYMMDD format
            edate: End date in YYYYMMDD format
            state: State FIPS code (optional)
            county: County code (optional)
            bbox: Bounding box as 'min_lon,min_lat,max_lon,max_lat' (optional)

        Returns:
            DataFrame with air quality data
        """
        endpoint = f"{self.BASE_URL}/sampleData/byState"

        params = {
            'email': self.email,
            'key': self.key,
            'param': parameter,
            'bdate': bdate,
            'edate': edate
        }

        if state:
            params['state'] = state
        if county:
            params['county'] = county
        if bbox:
            params['bbox'] = bbox

        try:
            logger.info(f"Fetching data from EPA AQS for parameter {parameter}, {bdate} to {edate}")
            response = requests.get(endpoint, params=params)
            response.raise_for_status()

            data = response.json()

            if 'Header' in data and data['Header'][0]['status'] != 'Success':
                error_msg = data['Header'][0].get('error', ['Unknown error'])
                logger.error(f"EPA AQS API error: {error_msg}")
                raise Exception(f"EPA AQS API error: {error_msg}")

            if 'Data' not in data or not data['Data']:
                logger.warning("No data returned from EPA AQS API")
                return pd.DataFrame()

            df = pd.DataFrame(data['Data'])

            # Standardize column names to match our sample data format
            column_mapping = {
                'date_local': 'date',
                'state_code': 'state',
                'county_code': 'county',
                'parameter': 'parameter',
                'units_of_measure': 'unit',
                'arithmetic_mean': 'value',
                'aqi': 'aqi'
            }

            # Rename columns that exist
            for old_col, new_col in column_mapping.items():
                if old_col in df.columns:
                    df = df.rename(columns={old_col: new_col})

            # Add city information (this would need to be looked up from lat/lon or provided separately)
            # For now, we'll add a placeholder
            if 'city' not in df.columns:
                df['city'] = 'Unknown'  # In real implementation, this would be derived from location

            # Ensure date is datetime
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'], errors='coerce')

            # Add basic validation for expected columns
            expected_columns = ['date', 'city', 'state', 'parameter', 'unit', 'value', 'aqi']
            missing_columns = set(expected_columns) - set(df.columns)
            if missing_columns:
                logger.warning(f"EPA AQS data missing expected columns: {missing_columns}")

            logger.info(f"Successfully loaded {len(df)} records from EPA AQS")
            return self.add_metadata(df, {
                'data_source': 'EPA Air Quality System (AQS)',
                'parameter': parameter,
                'date_range': f'{bdate} to {edate}'
            })

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching data from EPA AQS API: {e}")
            raise
        except Exception as e:
            logger.error(f"Error processing EPA AQS data: {e}")
            raise