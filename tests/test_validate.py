"""
Unit tests for validation and normalization components.
"""
import pytest
import pandas as pd
import numpy as np
from datetime import datetime
from src.ingestion.validator import (
    DataValidator, DataNormalizer, DuplicateDetector, DataQualityReporter,
    validate_data, normalize_data, handle_duplicates, generate_quality_report
)


def test_data_validator_basic():
    """Test basic validation functionality."""
    validator = DataValidator()
    df = pd.DataFrame({
        'date': ['2024-01-01', '2024-01-02'],
        'value': [10, 20],
        'city': ['NY', 'LA']
    })

    # Test with required columns
    is_valid, report = validator.validate_dataframe(df, required_columns=['date', 'value'])
    assert is_valid == True
    assert report['total_records'] == 2
    assert len(report['checks_passed']) > 0

    # Test missing column
    is_valid, report = validator.validate_dataframe(df, required_columns=['date', 'missing'])
    assert is_valid == False
    assert any('Missing required columns' in err for err in report['errors'])

    # Test column types
    is_valid, report = validator.validate_dataframe(df, column_types={'value': int, 'date': str})
    assert is_valid == True  # date is string, value is int

    # Test invalid type
    is_valid, report = validator.validate_dataframe(df, column_types={'value': str})  # value is int, expecting str -> still passes? Actually we check if can be converted; int can be converted to str, so passes.
    # Instead test bool expectation
    is_valid, report = validator.validate_dataframe(df, column_types={'value': bool})
    assert is_valid == False  # cannot convert int to bool meaningfully


def test_data_normalizer():
    """Test normalization functions."""
    normalizer = DataNormalizer()
    df = pd.DataFrame({
        'date': ['2024-01-01', '2024-01-02', 'invalid'],
        'value': ['10', '20.5', 'not_a_number'],
        'city': ['  new york  ', 'los angeles', 'CHICAGO'],
        'state': ['ny', 'ca', 'Il']
    })

    # Normalize dates
    df_norm = normalizer.normalize_datetime(df.copy(), 'date')
    assert pd.api.types.is_datetime64_any_dtype(df_norm['date'])
    assert df_norm['date'].isnull().sum() == 1  # invalid date became NaT

    # Normalize numeric
    df_norm = normalizer.normalize_numeric(df.copy(), ['value'])
    assert pd.api.types.is_numeric_dtype(df_norm['value'])
    assert df_norm['value'].isnull().sum() == 1  # non-numeric became NaN

    # Normalize text
    df_norm = normalizer.normalize_text(df.copy(), ['city', 'state'], strip_whitespace=True, lowercase=True)
    assert df_norm['city'].iloc[0] == 'new york'
    assert df_norm['state'].iloc[0] == 'ny'

    # Standardize location
    df_norm = normalizer.standardize_city_names(df.copy(), 'city')
    assert df_norm['city'].iloc[0] == 'New York'  # title case after strip

    df_norm = normalizer.standardize_state_codes(df.copy(), 'state')
    assert df_norm['state'].iloc[0] == 'NY'
    assert df_norm['state'].iloc[2] == 'IL'


def test_duplicate_detector():
    """Test duplicate detection and removal."""
    detector = DuplicateDetector()
    df = pd.DataFrame({
        'id': [1, 2, 2, 3, 3],
        'value': [10, 20, 20, 30, 30]
    })

    # Find duplicates
    dup = detector.find_duplicates(df, subset=['id', 'value'])
    assert len(dup) == 2  # two duplicate rows (the second 2 and second 3)

    # Remove duplicates
    df_clean, stats = detector.remove_duplicates(df, subset=['id', 'value'])
    assert len(df_clean) == 3  # unique rows
    assert stats['duplicates_removed'] == 2
    assert stats['initial_records'] == 5
    assert stats['final_records'] == 3

    # Test keeping last
    df_clean2, stats2 = detector.remove_duplicates(df, subset=['id', 'value'], keep='last')
    assert len(df_clean2) == 3
    # Should keep the last of each duplicate
    assert df_clean2.iloc[df_clean2['id']==2]['value'].iloc[0] == 20
    assert df_clean2.iloc[df_clean2['id']==3]['value'].iloc[0] == 30


def test_data_quality_reporter():
    """Test quality report generation."""
    reporter = DataQualityReporter()
    df = pd.DataFrame({
        'date': pd.to_datetime(['2024-01-01', '2024-01-02', '2024-01-03']),
        'value': [10.0, 20.0, 30.0],
        'city': ['NY', 'LA', 'CHI']
    })

    profile = reporter.generate_profile_report(df)
    assert profile['total_records'] == 3
    assert profile['total_columns'] == 3
    assert 'columns' in profile
    assert 'date' in profile['columns']
    assert profile['columns']['date']['null_count'] == 0
    assert profile['columns']['value']['mean'] == 20.0

    # Test quality summary
    quality_report = {
        'is_valid': True,
        'validation_score': 85.5,
        'total_records': 150,
        'errors': ['Error1', 'Error2'],
        'warnings': ['Warning1']
    }
    summary = reporter.generate_quality_summary(quality_report)
    assert '✅ VALID' in summary
    assert 'Validation Score: 85.5%' in summary
    assert 'Total Records: 150' in summary
    assert 'Errors (2):' in summary
    assert 'Warnings (1):' in summary


def test_convenience_functions():
    """Test convenience functions."""
    df = pd.DataFrame({
        'date': ['2024-01-01', '2024-01-02', '2024-01-03'],
        'value': [10, 20, 30],
        'city': ['NY', 'LA', 'CHI']
    })

    # Validate
    is_valid, report = validate_data(df, required_columns=['date', 'value'])
    assert is_valid == True

    # Normalize
    df_norm = normalize_data(df, datetime_columns=['date'])
    assert pd.api.types.is_datetime64_any_dtype(df_norm['date'])

    # Handle duplicates
    df_dup = pd.DataFrame({'a': [1,1,2], 'b': [2,2,3]})
    df_clean, stats = handle_duplicates(df_dup, subset=['a'])
    assert len(df_clean) == 2
    assert stats['duplicates_removed'] == 1

    # Generate quality report
    qr = generate_quality_report(df)
    assert 'timestamp' in qr
    assert qr['total_records'] == 3


if __name__ == "__main__":
    test_data_validator_basic()
    test_data_normalizer()
    test_duplicate_detector()
    test_data_quality_reporter()
    test_convenience_functions()
    print("All validation tests passed!")