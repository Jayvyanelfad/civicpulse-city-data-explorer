"""
Data validation and quality checking components for CivicPulse ingestion pipeline.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class DataValidator:
    """Validates data quality and schema compliance."""

    def __init__(self):
        self.validation_rules = {}
        self.quality_reports = {}

    def add_validation_rule(self, name: str, rule_func, description: str = ""):
        """Add a validation rule."""
        self.validation_rules[name] = {
            'func': rule_func,
            'description': description
        }

    def validate_dataframe(self, df: pd.DataFrame,
                          required_columns: List[str] = None,
                          column_types: Dict[str, type] = None) -> Tuple[bool, Dict[str, Any]]:
        """
        Validate a DataFrame against required columns and types.

        Args:
            df: DataFrame to validate
            required_columns: List of column names that must be present
            column_types: Dictionary mapping column names to expected types

        Returns:
            Tuple of (is_valid, quality_report)
        """
        quality_report = {
            'timestamp': datetime.now().isoformat(),
            'total_records': len(df),
            'total_columns': len(df.columns),
            'checks_performed': [],
            'checks_passed': [],
            'checks_failed': [],
            'warnings': [],
            'errors': []
        }

        # Check required columns
        if required_columns:
            missing_cols = set(required_columns) - set(df.columns)
            if missing_cols:
                quality_report['errors'].append(f"Missing required columns: {missing_cols}")
                quality_report['checks_failed'].append('required_columns')
            else:
                quality_report['checks_passed'].append('required_columns')
            quality_report['checks_performed'].append('required_columns')

        # Check column types
        if column_types:
            type_errors = []
            for col, expected_type in column_types.items():
                if col in df.columns:
                    # Check if column can be converted to expected type
                    try:
                        if expected_type == datetime:
                            pd.to_datetime(df[col])
                        elif expected_type == bool:
                            # Check if values are boolean-like
                            unique_vals = df[col].dropna().unique()
                            if not all(isinstance(val, (bool, np.bool_)) or
                                     str(val).lower() in ['true', 'false', '1', '0']
                                     for val in unique_vals):
                                type_errors.append(f"Column {col} contains non-boolean values")
                        elif expected_type in [int, float]:
                            pd.to_numeric(df[col], errors='raise')
                        # For string and other types, we assume they're OK if column exists
                    except Exception as e:
                        type_errors.append(f"Column {col} type mismatch: {e}")

            if type_errors:
                quality_report['errors'].extend(type_errors)
                quality_report['checks_failed'].append('column_types')
            else:
                quality_report['checks_passed'].append('column_types')
            quality_report['checks_performed'].append('column_types')

        # Run custom validation rules
        for rule_name, rule_info in self.validation_rules.items():
            try:
                is_valid, message = rule_info['func'](df)
                if is_valid:
                    quality_report['checks_passed'].append(rule_name)
                else:
                    quality_report['checks_failed'].append(rule_name)
                    if message:
                        quality_report['warnings'].append(f"{rule_name}: {message}")
                quality_report['checks_performed'].append(rule_name)
            except Exception as e:
                quality_report['errors'].append(f"Validation rule {rule_name} failed: {e}")
                quality_report['checks_failed'].append(rule_name)
                quality_report['checks_performed'].append(rule_name)

        # Calculate overall validity
        is_valid = len(quality_report['errors']) == 0
        quality_report['is_valid'] = is_valid
        quality_report['validation_score'] = (
            len(quality_report['checks_passed']) /
            max(len(quality_report['checks_performed']), 1)
        ) * 100

        return is_valid, quality_report


class DataNormalizer:
    """Normalizes data formats and values."""

    @staticmethod
    def normalize_datetime(df: pd.DataFrame, column: str = 'date') -> pd.DataFrame:
        """Normalize datetime column to pandas datetime."""
        if column in df.columns:
            df[column] = pd.to_datetime(df[column], errors='coerce')
            # Log any conversion issues
            null_count = df[column].isnull().sum()
            if null_count > 0:
                logger.warning(f"{null_count} values could not be parsed as dates in column '{column}'")
        return df

    @staticmethod
    def normalize_numeric(df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
        """Normalize specified columns to numeric values."""
        for col in columns:
            if col in df.columns:
                original_count = df[col].notnull().sum()
                df[col] = pd.to_numeric(df[col], errors='coerce')
                new_count = df[col].notnull().sum()
                converted = original_count - new_count
                if converted > 0:
                    logger.warning(f"{converted} values could not be converted to numeric in column '{col}'")
        return df

    @staticmethod
    def normalize_text(df: pd.DataFrame, columns: List[str],
                      strip_whitespace: bool = True,
                      lowercase: bool = False) -> pd.DataFrame:
        """Normalize text columns."""
        for col in columns:
            if col in df.columns:
                if strip_whitespace:
                    df[col] = df[col].astype(str).str.strip()
                if lowercase:
                    df[col] = df[col].str.lower()
        return df

    @staticmethod
    def standardize_city_names(df: pd.DataFrame, city_column: str = 'city') -> pd.DataFrame:
        """Standardize city names (basic implementation)."""
        if city_column in df.columns:
            # Basic standardization - trim whitespace and title case
            df[city_column] = df[city_column].astype(str).str.strip().str.title()
        return df

    @staticmethod
    def standardize_state_codes(df: pd.DataFrame, state_column: str = 'state') -> pd.DataFrame:
        """Standardize state codes to uppercase."""
        if state_column in df.columns:
            df[state_column] = df[state_column].astype(str).str.upper().str.strip()
        return df

    @staticmethod
    def normalize_units(df: pd.DataFrame, value_column: str = 'value',
                       unit_column: str = 'unit') -> pd.DataFrame:
        """Normalize values based on units (basic implementation)."""
        # This would be expanded based on specific unit conversion needs
        if value_column in df.columns and unit_column in df.columns:
            # Example: Convert Fahrenheit to Celsius if unit indicates F
            # This is a placeholder for more sophisticated unit handling
            pass
        return df


class DuplicateDetector:
    """Detects and handles duplicate records."""

    @staticmethod
    def find_duplicates(df: pd.DataFrame,
                       subset: List[str] = None,
                       keep: str = 'first') -> pd.DataFrame:
        """
        Find duplicate records in a DataFrame.

        Args:
            df: DataFrame to check
            subset: Columns to consider for identifying duplicates
            keep: Which duplicates to keep ('first', 'last', False)

        Returns:
            DataFrame containing duplicate rows
        """
        if subset is None:
            # Use all columns if subset not specified
            duplicate_mask = df.duplicated(keep=keep)
        else:
            duplicate_mask = df.duplicated(subset=subset, keep=keep)

        return df[duplicate_mask]

    @staticmethod
    def remove_duplicates(df: pd.DataFrame,
                         subset: List[str] = None,
                         keep: str = 'first') -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Remove duplicate records and return stats.

        Args:
            df: DataFrame to process
            subset: Columns to consider for identifying duplicates
            keep: Which duplicates to keep ('first', 'last', False)

        Returns:
            Tuple of (cleaned_dataframe, removal_stats)
        """
        initial_count = len(df)

        if subset is None:
            cleaned_df = df.drop_duplicates(keep=keep)
        else:
            cleaned_df = df.drop_duplicates(subset=subset, keep=keep)

        removed_count = initial_count - len(cleaned_df)

        stats = {
            'initial_records': initial_count,
            'duplicates_removed': removed_count,
            'final_records': len(cleaned_df),
            'duplicate_percentage': (removed_count / initial_count * 100) if initial_count > 0 else 0
        }

        return cleaned_df, stats


class DataQualityReporter:
    """Generates data quality reports."""

    @staticmethod
    def generate_profile_report(df: pd.DataFrame) -> Dict[str, Any]:
        """Generate a basic profile report of the DataFrame."""
        if df.empty:
            return {
                'error': 'DataFrame is empty',
                'total_records': 0,
                'total_columns': 0
            }

        profile = {
            'timestamp': datetime.now().isoformat(),
            'total_records': len(df),
            'total_columns': len(df.columns),
            'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024 / 1024,
            'columns': {}
        }

        for col in df.columns:
            col_info = {
                'dtype': str(df[col].dtype),
                'null_count': df[col].isnull().sum(),
                'null_percentage': (df[col].isnull().sum() / len(df) * 100) if len(df) > 0 else 0,
                'unique_count': df[col].nunique(),
                'unique_percentage': (df[col].nunique() / len(df) * 100) if len(df) > 0 else 0
            }

            # Add type-specific statistics
            if pd.api.types.is_numeric_dtype(df[col]):
                col_info.update({
                    'mean': df[col].mean(),
                    'median': df[col].median(),
                    'std': df[col].std(),
                    'min': df[col].min(),
                    'max': df[col].max(),
                    'q25': df[col].quantile(0.25),
                    'q75': df[col].quantile(0.75)
                })
            elif pd.api.types.is_datetime64_any_dtype(df[col]):
                col_info.update({
                    'min_date': df[col].min(),
                    'max_date': df[col].max(),
                    'date_range_days': (df[col].max() - df[col].min()).days if not df[col].isnull().all() else None
                })
            else:
                # For categorical/text data
                top_values = df[col].value_counts().head(5)
                col_info['top_values'] = top_values.to_dict() if not top_values.empty else {}

            profile['columns'][col] = col_info

        return profile

    @staticmethod
    def generate_quality_summary(quality_report: Dict[str, Any]) -> str:
        """Generate a human-readable quality summary."""
        if not quality_report.get('is_valid', False):
            status = "❌ INVALID"
        else:
            status = "✅ VALID"

        score = quality_report.get('validation_score', 0)
        records = quality_report.get('total_records', 0)

        summary = f"{status} Data Quality Report\n"
        summary += f"Validation Score: {score:.1f}%\n"
        summary += f"Total Records: {records:,}\n"

        if quality_report.get('errors'):
            summary += f"\nErrors ({len(quality_report['errors'])}):\n"
            for error in quality_report['errors'][:5]:  # Show first 5 errors
                summary += f"  • {error}\n"
            if len(quality_report['errors']) > 5:
                summary += f"  • ... and {len(quality_report['errors']) - 5} more\n"

        if quality_report.get('warnings'):
            summary += f"\nWarnings ({len(quality_report['warnings'])}):\n"
            for warning in quality_report['warnings'][:5]:  # Show first 5 warnings
                summary += f"  • {warning}\n"
            if len(quality_report['warnings']) > 5:
                summary += f"  • ... and {len(quality_report['warnings']) - 5} more\n"

        return summary


# Convenience functions for easy usage
def validate_data(df: pd.DataFrame,
                 required_columns: List[str] = None,
                 column_types: Dict[str, type] = None) -> Tuple[bool, Dict[str, Any]]:
    """Convenience function for quick data validation."""
    validator = DataValidator()
    return validator.validate_dataframe(df, required_columns, column_types)


def normalize_data(df: pd.DataFrame,
                  datetime_columns: List[str] = None,
                  numeric_columns: List[str] = None,
                  text_columns: List[str] = None,
                  standardize_location: bool = True) -> pd.DataFrame:
    """Convenience function for quick data normalization."""
    normalizer = DataNormalizer()

    if datetime_columns:
        for col in datetime_columns:
            df = normalizer.normalize_datetime(df, col)

    if numeric_columns:
        df = normalizer.normalize_numeric(df, numeric_columns)

    if text_columns:
        df = normalizer.normalize_text(df, text_columns)

    if standardize_location:
        df = normalizer.standardize_city_names(df, 'city')
        df = normalizer.standardize_state_codes(df, 'state')

    return df


def handle_duplicates(df: pd.DataFrame,
                     subset: List[str] = None,
                     keep: str = 'first') -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Convenience function for duplicate handling."""
    detector = DuplicateDetector()
    return detector.remove_duplicates(df, subset, keep)


def generate_quality_report(df: pd.DataFrame) -> Dict[str, Any]:
    """Generate a comprehensive quality report."""
    reporter = DataQualityReporter()
    return reporter.generate_profile_report(df)