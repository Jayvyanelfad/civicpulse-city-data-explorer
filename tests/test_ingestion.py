"""
Unit tests for the ingestion module.
"""
import pytest
import pandas as pd
import tempfile
import os
from src.ingestion.base_connector import CSVConnector, JSONConnector
from src.ingestion.manager import IngestionManager


def test_csv_connector():
    """Test CSV connector functionality."""
    # Create a temporary CSV file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write("date,value\n2024-01-01,10\n2024-01-02,20\n")
        temp_file = f.name

    try:
        connector = CSVConnector("test_csv", temp_file)
        df = connector.load_data()

        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert list(df.columns) == ["date", "value"]
        assert df.iloc[0]["value"] == 10
        assert df.iloc[1]["value"] == 20

        # Test metadata
        metadata = connector.get_metadata()
        assert metadata["connector_name"] == "test_csv"
        assert "ingestion_timestamp" in metadata

    finally:
        os.unlink(temp_file)


def test_json_connector():
    """Test JSON connector functionality."""
    # Create a temporary JSON file
    import json
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        data = [{"date": "2024-01-01", "value": 10}, {"date": "2024-01-02", "value": 20}]
        json.dump(data, f)
        temp_file = f.name

    try:
        connector = JSONConnector("test_json", temp_file)
        df = connector.load_data()

        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert list(df.columns) == ["date", "value"]

    finally:
        os.unlink(temp_file)


def test_ingestion_manager():
    """Test ingestion manager functionality."""
    manager = IngestionManager()

    # Create temporary CSV file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write("date,value\n2024-01-01,100\n2024-01-02,200\n")
        temp_file = f.name

    try:
        # Add connector to manager
        connector = CSVConnector("test_manager_csv", temp_file)
        manager.add_connector("test_manager_csv", connector)

        # Get connector
        retrieved_connector = manager.get_connector("test_manager_csv")
        assert retrieved_connector is not None
        assert retrieved_connector.name == "test_manager_csv"

        # Load data through manager
        df = manager.load_data_from_connector("test_manager_csv")
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert df.iloc[0]["value"] == 100

        # Test loading non-existent connector
        df_none = manager.load_data_from_connector("non_existent")
        assert df_none is None

    finally:
        os.unlink(temp_file)


if __name__ == "__main__":
    test_csv_connector()
    test_json_connector()
    test_ingestion_manager()
    print("All tests passed!")