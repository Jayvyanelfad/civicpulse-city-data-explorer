"""
Unit tests for the configuration module.
"""
import os
from src.config import Config


def test_config_defaults():
    """Test configuration with default values (no .env file)."""
    # Temporarily clear relevant environment variables
    old_epa_email = os.environ.pop('EPA_AQS_EMAIL', None)
    old_epa_key = os.environ.pop('EPA_AQS_KEY', None)
    old_noaa_token = os.environ.pop('NOAA_CDO_TOKEN', None)
    old_bts_key = os.environ.pop('USDOT_BTS_API_KEY', None)

    try:
        config = Config()

        # Check that credentials are None when not set
        assert config.epa_aqs_email is None
        assert config.epa_aqs_key is None
        assert config.noaa_cdo_token is None
        assert config.usdot_bts_api_key is None

        # Check that credential checking methods return False
        assert not config.has_epa_credentials()
        assert not config.has_noaa_credentials()
        assert not config.has_bts_credentials()

        # Check default cache settings
        assert config.cache_enabled == True  # Default from os.getenv
        assert config.cache_directory == './cache'
        assert config.cache_expire_hours == 24
        assert config.debug == False

    finally:
        # Restore environment variables
        if old_epa_email is not None:
            os.environ['EPA_AQS_EMAIL'] = old_epa_email
        if old_epa_key is not None:
            os.environ['EPA_AQS_KEY'] = old_epa_key
        if old_noaa_token is not None:
            os.environ['NOAA_CDO_TOKEN'] = old_noaa_token
        if old_bts_key is not None:
            os.environ['USDOT_BTS_API_KEY'] = old_bts_key


def test_config_with_values():
    """Test configuration with environment variables set."""
    # Set test environment variables
    os.environ['EPA_AQS_EMAIL'] = 'test@example.com'
    os.environ['EPA_AQS_KEY'] = 'test_key_123'
    os.environ['NOAA_CDO_TOKEN'] = 'noaa_token_456'
    os.environ['USDOT_BTS_API_KEY'] = 'bts_key_789'
    os.environ['CACHE_ENABLED'] = 'false'
    os.environ['CACHE_DIRECTORY'] = '/tmp/cache'
    os.environ['CACHE_EXPIRE_HOURS'] = '12'
    os.environ['DEBUG'] = 'true'

    try:
        config = Config()

        # Check that credentials are set correctly
        assert config.epa_aqs_email == 'test@example.com'
        assert config.epa_aqs_key == 'test_key_123'
        assert config.noaa_cdo_token == 'noaa_token_456'
        assert config.usdot_bts_api_key == 'bts_key_789'

        # Check that credential checking methods return True
        assert config.has_epa_credentials()
        assert config.has_noaa_credentials()
        assert config.has_bts_credentials()

        # Check custom settings
        assert config.cache_enabled == False
        assert config.cache_directory == '/tmp/cache'
        assert config.cache_expire_hours == 12
        assert config.debug == True

        # Check config dictionary output
        config_dict = config.to_dict()
        assert config_dict['has_epa_credentials'] == True
        assert config_dict['has_noaa_credentials'] == True
        assert config_dict['has_bts_credentials'] == True
        assert config_dict['cache_enabled'] == False
        assert config_dict['cache_directory'] == '/tmp/cache'
        assert config_dict['cache_expire_hours'] == 12
        assert config_dict['debug'] == True

    finally:
        # Clean up environment variables
        for var in ['EPA_AQS_EMAIL', 'EPA_AQS_KEY', 'NOAA_CDO_TOKEN',
                   'USDOT_BTS_API_KEY', 'CACHE_ENABLED', 'CACHE_DIRECTORY',
                   'CACHE_EXPIRE_HOURS', 'DEBUG']:
            os.environ.pop(var, None)


if __name__ == "__main__":
    test_config_defaults()
    test_config_with_values()
    print("All configuration tests passed!")