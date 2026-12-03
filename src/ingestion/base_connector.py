"""
Base connector class for data ingestion in CivicPulse.
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd
from pathlib import Path
import logging
from datetime import datetime

# Import validation and normalization components
from .validator import DataValidator, DataNormalizer, DuplicateDetector, DataQualityReporter

logger = logging.getLogger(__name__)


class BaseConnector(ABC):
    """Base class for all data connectors."""

    def __init__(self, name: str):
        self.name = name
        self.metadata = {
            'connector_name': name,
            'ingestion_timestamp': None,
            'source_info': {}
        }
        # Initialize data quality components
        self.validator = DataValidator()
        self.normalizer = DataNormalizer()
        self.deduplicator = DuplicateDetector()
        self.quality_reporter = DataQualityReporter()
        self.quality_report = {}

    @abstractmethod
    def load_data(self) -> pd.DataFrame:
        """Load data from the source. Must be implemented by subclasses."""
        pass

    def validate_schema(self, df: pd.DataFrame, required_columns: List[str]) -> bool:
        """Validate that the DataFrame has all required columns."""
        missing_columns = set(required_columns) - set(df.columns)
        if missing_columns:
            logger.error(f"Missing columns in {self.name}: {missing_columns}")
            return False
        return True

    def normalize_dates(self, df: pd.DataFrame, date_column: str = 'date') -> pd.DataFrame:
        """Normalize date column to datetime."""
        if date_column in df.columns:
            df[date_column] = pd.to_datetime(df[date_column], errors='coerce')
            null_count = df[date_column].isnull().sum()
            if null_count > 0:
                logger.warning(f"{null_count} values could not be parsed as dates in column '{date_column}'")
        return df

    def add_metadata(self, df: pd.DataFrame, additional_info: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
        """Add metadata to the DataFrame."""
        self.metadata['ingestion_timestamp'] = datetime.now().isoformat()
        if additional_info:
            self.metadata['source_info'].update(additional_info)

        # Add metadata as DataFrame attributes (not columns to keep data clean)
        df.attrs['connector_metadata'] = self.metadata.copy()
        return df

    def get_metadata(self) -> Dict[str, Any]:
        """Get connector metadata."""
        return self.metadata.copy()

    def validate_data(self, df: pd.DataFrame,
                     required_columns: List[str] = None,
                     column_types: Dict[str, type] = None) -> Tuple[bool, Dict[str, Any]]:
        """
        Validate data using the connector's validator.

        Args:
            df: DataFrame to validate
            required_columns: List of required column names
            column_types: Dictionary mapping column names to expected types

        Returns:
            Tuple of (is_valid, quality_report)
        """
        is_valid, quality_report = self.validator.validate_dataframe(df, required_columns, column_types)
        self.quality_report = quality_report
        return is_valid, quality_report

    def normalize_data(self, df: pd.DataFrame,
                      datetime_columns: List[str] = None,
                      numeric_columns: List[str] = None,
                      text_columns: List[str] = None,
                      standardize_location: bool = True) -> pd.DataFrame:
        """
        Normalize data using the connector's normalizer.

        Args:
            df: DataFrame to normalize
            datetime_columns: List of datetime column names to normalize
            numeric_columns: List of numeric column names to normalize
            text_columns: List of text column names to normalize
            standardize_location: Whether to standardize city/state columns

        Returns:
            Normalized DataFrame
        """
        if datetime_columns:
            for col in datetime_columns:
                df = self.normalizer.normalize_datetime(df, col)

        if numeric_columns:
            df = self.normalizer.normalize_numeric(df, numeric_columns)

        if text_columns:
            df = self.normalizer.normalize_text(df, text_columns)

        if standardize_location:
            df = self.normalizer.standardize_city_names(df, 'city')
            df = self.normalizer.standardize_state_codes(df, 'state')

        return df

    def handle_duplicates(self, df: pd.DataFrame,
                         subset: List[str] = None,
                         keep: str = 'first') -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Handle duplicate records using the connector's deduplicator.

        Args:
            df: DataFrame to process
            subset: Columns to consider for identifying duplicates
            keep: Which duplicates to keep ('first', 'last', False)

        Returns:
            Tuple of (cleaned_dataframe, duplicate_stats)
        """
        return self.deduplicator.remove_duplicates(df, subset, keep)

    def get_quality_report(self) -> Dict[str, Any]:
        """Get the last generated quality report."""
        return self.quality_report.copy()

    def generate_quality_summary(self) -> str:
        """Generate a human-readable quality summary."""
        if self.quality_report:
            return self.quality_reporter.generate_quality_summary(self.quality_report)
        return "No quality report available"


class CSVConnector(BaseConnector):
    """Connector for CSV files."""

    def __init__(self, name: str, file_path: str):
        super().__init__(name)
        self.file_path = Path(file_path)

    def load_data(self) -> pd.DataFrame:
        """Load data from CSV file."""
        try:
            df = pd.read_csv(self.file_path)
            logger.info(f"Loaded {len(df)} records from {self.file_path}")
            return df
        except Exception as e:
            logger.error(f"Error loading CSV from {self.file_path}: {e}")
            raise


class JSONConnector(BaseConnector):
    """Connector for JSON files."""

    def __init__(self, name: str, file_path: str):
        super().__init__(name)
        self.file_path = Path(file_path)

    def load_data(self) -> pd.DataFrame:
        """Load data from JSON file."""
        try:
            df = pd.read_json(self.file_path)
            logger.info(f"Loaded {len(df)} records from {self.file_path}")
            return df
        except Exception as e:
            logger.error(f"Error loading JSON from {self.file_path}: {e}")
            raise


class APIConnector(BaseConnector):
    """Base class for API connectors."""

    def __init__(self, name: str, base_url: str):
        super().__init__(name)
        self.base_url = base_url
        self.session = None

    def load_data(self) -> pd.DataFrame:
        """Load data from API. To be implemented by specific API connectors."""
        raise NotImplementedError("APIConnector.load_data() must be implemented by subclasses")