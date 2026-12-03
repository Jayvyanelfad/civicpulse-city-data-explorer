"""
NOAA Climate Data Online (CDO) connector for CivicPulse.
"""
import requests
import pandas as pd
from typing import Dict, List, Optional
from .base_connector import APIConnector
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class NOAAODConnector(APIConnector):
    """Connector for NOAA Climate Data Online (CDO) API."""

    BASE_URL = "https://www.ncei.noaa.gov/cdo-web/api/v2"

    def __init__(self, token: str):
        super().__init__("NOAA_CDO", self.BASE_URL)
        self.token = token
        self.headers = {'token': token}

    def load_data(self, datasetid: str, datatypeid: str, startdate: str, enddate: str,
                  locationid: Optional[str] = None, limit: int = 1000) -> pd.DataFrame:
        """
        Load data from NOAA CDO API.

        Args:
            datasetid: Dataset ID (e.g., 'GHCND' for daily summaries)
            datatypeid: Data type ID (e.g., 'TMAX' for max temperature)
            startdate: Start date in YYYY-MM-DD format
            enddate: End date in YYYY-MM-DD format
            locationid: Location ID (e.g., 'FIPS:36' for New York state)
            limit: Maximum number of records to return

        Returns:
            DataFrame with weather data
        """
        endpoint = f"{self.BASE_URL}/data"

        params = {
            'datasetid': datasetid,
            'datatypeid': datatypeid,
            'startdate': startdate,
            'enddate': enddate,
            'limit': limit
        }

        if locationid:
            params['locationid'] = locationid

        try:
            logger.info(f"Fetching data from NOAA CDO for {datatypeid}, {startdate} to {enddate}")
            response = requests.get(endpoint, headers=self.headers, params=params)
            response.raise_for_status()

            data = response.json()

            if 'results' not in data or not data['results']:
                logger.warning("No data returned from NOAA CDO API")
                return pd.DataFrame()

            df = pd.DataFrame(data['results'])

            # Standardize column names
            column_mapping = {
                'date': 'date',
                'datatype': 'parameter',
                'value': 'value',
                'station': 'station_id'
            }

            # Rename columns that exist
            for old_col, new_col in column_mapping.items():
                if old_col in df.columns:
                    df = df.rename(columns={old_col: new_col})

            # Add city/state information (would need to be looked up from station metadata)
            # For now, placeholders
            if 'city' not in df.columns:
                df['city'] = 'Unknown'
            if 'state' not in df.columns:
                df['state'] = 'Unknown'

            # Ensure date is datetime
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'], errors='coerce')

            # Normalize temperature values from tenths of degrees to actual degrees
            if 'value' in df.columns and datatypeid == 'TMAX':
                df['value'] = df['value'] / 10.0

            logger.info(f"Successfully loaded {len(df)} records from NOAA CDO")
            return self.add_metadata(df, {
                'data_source': 'NOAA Climate Data Online (CDO)',
                'dataset': datasetid,
                'datatype': datatypeid,
                'date_range': f'{startdate} to {enddate}'
            })

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching data from NOAA CDO API: {e}")
            raise
        except Exception as e:
            logger.error(f"Error processing NOAA CDO data: {e}")
            raise