"""
Ingestion manager for CivicPulse - provides easy access to all connectors.
"""
from typing import Dict, Any, List, Optional
import pandas as pd
import logging

from .base_connector import BaseConnector, CSVConnector, JSONConnector
from .epa_aqs_connector import EPAAQSConnector
from .noaa_cdo_connector import NOAAODConnector
from .usdot_bts_connector import USDOTBTSConnector

logger = logging.getLogger(__name__)


class IngestionManager:
    """Manager class to handle all data ingestion operations."""

    def __init__(self):
        self.connectors: Dict[str, BaseConnector] = {}
        logger.info("Initialized IngestionManager")

    def add_connector(self, name: str, connector: BaseConnector):
        """Add a connector to the manager."""
        self.connectors[name] = connector
        logger.info(f"Added connector: {name}")

    def get_connector(self, name: str) -> Optional[BaseConnector]:
        """Get a connector by name."""
        return self.connectors.get(name)

    def load_data_from_connector(self, name: str, **kwargs) -> Optional[pd.DataFrame]:
        """
        Load data using a specific connector.

        Args:
            name: Name of the connector to use
            **kwargs: Arguments to pass to the connector's load_data method

        Returns:
            DataFrame with the loaded data, or None if connector not found
        """
        connector = self.get_connector(name)
        if connector is None:
            logger.error(f"Connector '{name}' not found")
            return None

        try:
            df = connector.load_data(**kwargs)
            logger.info(f"Loaded data using connector '{name}'")
            return df
        except Exception as e:
            logger.error(f"Error loading data with connector '{name}': {e}")
            return None

    def load_multiple_sources(self, connector_configs: List[Dict[str, Any]]) -> Dict[str, pd.DataFrame]:
        """
        Load data from multiple sources.

        Args:
            connector_configs: List of dictionaries with keys:
                - 'name': connector name
                - 'connector': connector instance (optional, if not using manager's stored connector)
                - 'kwargs': arguments for load_data method

        Returns:
            Dictionary mapping connector names to DataFrames
        """
        results = {}

        for config in connector_configs:
            name = config['name']
            connector = config.get('connector')  # May be provided directly
            kwargs = config.get('kwargs', {})

            if connector is None:
                connector = self.get_connector(name)

            if connector is None:
                logger.error(f"Connector '{name}' not found for multi-source loading")
                results[name] = pd.DataFrame()
                continue

            try:
                df = connector.load_data(**kwargs)
                results[name] = df
                logger.info(f"Loaded {len(df)} records from connector '{name}'")
            except Exception as e:
                logger.error(f"Error loading data from connector '{name}': {e}")
                results[name] = pd.DataFrame()

        return results


# Convenience functions for quick access
def create_epa_aqs_connector(email: str, key: str) -> EPAAQSConnector:
    """Create an EPA AQS connector."""
    return EPAAQSConnector(email, key)


def create_noaa_cdo_connector(token: str) -> NOAAODConnector:
    """Create a NOAA CDO connector."""
    return NOAAODConnector(token)


def create_usdot_bts_connector(api_key: str) -> USDOTBTSConnector:
    """Create a USDOT BTS connector."""
    return USDOTBTSConnector(api_key)


def create_csv_connector(name: str, file_path: str) -> CSVConnector:
    """Create a CSV connector."""
    return CSVConnector(name, file_path)


def create_json_connector(name: str, file_path: str) -> JSONConnector:
    """Create a JSON connector."""
    return JSONConnector(name, file_path)
