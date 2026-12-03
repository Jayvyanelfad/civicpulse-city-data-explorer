"""
Mock tests for ingestion module APIs that work without network access.
"""
import pytest
import pandas as pd
from unittest.mock import Mock, patch
from src.ingestion.epa_aqs_connector import EPAAQSConnector
from src.ingestion.noaa_cdo_connector import NOAAODConnector
from src.ingestion.usdot_bts_connector import USDOTBTSConnector


def test_epa_aqs_connector_mock():
    """Test EPA AQS connector with mocked API response."""
    # Create mock response data
    mock_response_data = {
        "Header": [
            {
                "status": "Success"
            }
        ],
        "Data": [
            {
                "date_local": "2024-01-01",
                "state_code": "06",
                "county_code": "037",
                "parameter": "44201",
                "units_of_measure": "µg/m³",
                "arithmetic_mean": 12.5,
                "aqi": 45
            },
            {
                "date_local": "2024-01-02",
                "state_code": "06",
                "county_code": "037",
                "parameter": "44201",
                "units_of_measure": "µg/m³",
                "arithmetic_mean": 10.8,
                "aqi": 40
            }
        ]
    }

    # Mock the requests.get call
    with patch('requests.get') as mock_get:
        # Setup mock response
        mock_response = Mock()
        mock_response.json.return_value = mock_response_data
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        # Create connector and test
        connector = EPAAQSConnector("test@example.com", "test_key")
        df = connector.load_data(
            parameter='44201',
            bdate='20240101',
            edate='20240102',
            state='06'
        )

        # Assertions
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert 'date' in df.columns
        assert 'state' in df.columns
        assert 'county' in df.columns
        assert 'parameter' in df.columns
        assert 'unit' in df.columns
        assert 'value' in df.columns
        assert 'aqi' in df.columns
        assert df.iloc[0]['value'] == 12.5
        assert df.iloc[1]['value'] == 10.8
        assert df.iloc[0]['aqi'] == 45
        assert df.iloc[1]['aqi'] == 40

        # Verify the API was called with correct parameters
        mock_get.assert_called_once()
        args, kwargs = mock_get.call_args
        assert 'params' in kwargs
        params = kwargs['params']
        assert params['email'] == 'test@example.com'
        assert params['key'] == 'test_key'
        assert params['param'] == '44201'
        assert params['bdate'] == '20240101'
        assert params['edate'] == '20240102'
        assert params['state'] == '06'


def test_epa_aqs_connector_error_handling():
    """Test EPA AQS connector error handling."""
    # Mock response with error
    mock_response_data = {
        "Header": [
            {
                "status": "Failed",
                "error": ["Email and/or key are invalid."]
            }
        ]
    }

    with patch('requests.get') as mock_get:
        mock_response = Mock()
        mock_response.json.return_value = mock_response_data
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        connector = EPAAQSConnector("invalid@example.com", "invalid_key")

        # Should raise an exception
        with pytest.raises(Exception, match="EPA AQS API error"):
            connector.load_data(
                parameter='44201',
                bdate='20240101',
                edate='20240102'
            )


def test_noaa_cdo_connector_mock():
    """Test NOAA CDO connector with mocked API response."""
    # Create mock response data
    mock_response_data = {
        "results": [
            {
                "date": "2024-01-01",
                "datatype": "TMAX",
                "value": 250,  # Tenths of degrees C
                "station": "USW00094728"
            },
            {
                "date": "2024-01-02",
                "datatype": "TMAX",
                "value": 265,  # Tenths of degrees C
                "station": "USW00094728"
            }
        ]
    }

    with patch('requests.get') as mock_get:
        mock_response = Mock()
        mock_response.json.return_value = mock_response_data
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        connector = NOAAODConnector("test_token")
        df = connector.load_data(
            datasetid='GHCND',
            datatypeid='TMAX',
            startdate='2024-01-01',
            enddate='2024-01-02',
            locationid='FIPS:36'
        )

        # Assertions
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert 'date' in df.columns
        assert 'parameter' in df.columns
        assert 'value' in df.columns
        assert 'station_id' in df.columns

        # Check that temperature values were converted from tenths of degrees C
        assert abs(df.iloc[0]['value'] - 25.0) < 0.01  # 25.0°C
        assert abs(df.iloc[1]['value'] - 26.5) < 0.01  # 26.5°C

        # Verify API call
        mock_get.assert_called_once()
        args, kwargs = mock_get.call_args
        assert 'headers' in kwargs
        assert kwargs['headers']['token'] == 'test_token'
        assert 'params' in kwargs
        params = kwargs['params']
        assert params['datasetid'] == 'GHCND'
        assert params['datatypeid'] == 'TMAX'
        assert params['startdate'] == '2024-01-01'
        assert params['enddate'] == '2024-01-02'
        assert params['locationid'] == 'FIPS:36'


def test_usdot_bts_connector_mock():
    """Test USDOT BTS connector with mocked API response."""
    # Create mock response data
    mock_response_data = {
        "data": [
            {
                "year": "2024",
                "city": "New York",
                "state": "NY",
                "mode": "rail",
                "ridership": 1250000
            },
            {
                "year": "2023",
                "city": "Los Angeles",
                "state": "CA",
                "mode": "rail",
                "ridership": 980000
            }
        ]
    }

    with patch('requests.get') as mock_get:
        mock_response = Mock()
        mock_response.json.return_value = mock_response_data
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        connector = USDOTBTSConnector("test_api_key")
        df = connector.load_data(
            endpoint='transit/ridership',
            parameters={'time': 'Y', 'mode': 'rail'}
        )

        # Assertions
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 2
        assert 'date' in df.columns
        assert 'city' in df.columns
        assert 'state' in df.columns
        assert 'mode' in df.columns
        assert 'value' in df.columns
        assert 'unit' in df.columns

        # Check that dates were created from years
        assert df.iloc[0]['date'].year == 2024
        assert df.iloc[1]['date'].year == 2023

        # Check values
        assert df.iloc[0]['value'] == 1250000
        assert df.iloc[1]['value'] == 980000

        # Verify API call
        mock_get.assert_called_once()
        args, kwargs = mock_get.call_args
        assert 'headers' in kwargs
        assert kwargs['headers']['api_key'] == 'test_api_key'
        assert 'params' in kwargs
        params = kwargs['params']
        assert params['time'] == 'Y'
        assert params['mode'] == 'rail'
        assert params['api_key'] == 'test_api_key'


def test_connector_validation_and_normalization():
    """Test that connectors properly use validation and normalization."""
    # Test with EPA AQS connector
    mock_response_data = {
        "Header": [
            {
                "status": "Success"
            }
        ],
        "Data": [
            {
                "date_local": "2024-01-01",
                "state_code": "06",
                "county_code": "037",
                "parameter": "44201",
                "units_of_measure": "µg/m³",
                "arithmetic_mean": 12.5,
                "aqi": 45
            }
        ]
    }

    with patch('requests.get') as mock_get:
        mock_response = Mock()
        mock_response.json.return_value = mock_response_data
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        connector = EPAAQSConnector("test@example.com", "test_key")
        df = connector.load_data(
            parameter='44201',
            bdate='20240101',
            edate='20240101',
            state='06'
        )

        # Validate the data to populate quality report
        required_columns = ['date', 'city', 'state', 'parameter', 'unit', 'value', 'aqi']
        is_valid, quality_report = connector.validate_data(df, required_columns=required_columns)

        # Check that quality report was generated
        assert 'timestamp' in quality_report
        assert 'total_records' in quality_report
        assert quality_report['total_records'] == 1
        assert is_valid == True  # Should be valid with our mock data

        # Check that we can generate a quality summary
        quality_summary = connector.generate_quality_summary()
        assert isinstance(quality_summary, str)
        assert len(quality_summary) > 0


if __name__ == "__main__":
    test_epa_aqs_connector_mock()
    test_epa_aqs_connector_error_handling()
    test_noaa_cdo_connector_mock()
    test_usdot_bts_connector_mock()
    test_connector_validation_and_normalization()
    print("All mock tests passed!")