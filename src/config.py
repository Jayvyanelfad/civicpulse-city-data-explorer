"""
Configuration management for CivicPulse.
Handles loading environment variables and providing configuration to the application.
"""
import os
from pathlib import Path
from typing import Optional, Dict, Any
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent.parent / '.env'
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    # Also try loading from current directory as fallback
    load_dotenv()


class Config:
    """Configuration class for CivicPulse application."""

    def __init__(self):
        self.epa_aqs_email = os.getenv('EPA_AQS_EMAIL')
        self.epa_aqs_key = os.getenv('EPA_AQS_KEY')
        self.noaa_cdo_token = os.getenv('NOAA_CDO_TOKEN')
        self.usdot_bts_api_key = os.getenv('USDOT_BTS_API_KEY')

        # Cache settings
        self.cache_enabled = os.getenv('CACHE_ENABLED', 'true').lower() == 'true'
        self.cache_directory = os.getenv('CACHE_DIRECTORY', './cache')
        self.cache_expire_hours = int(os.getenv('CACHE_EXPIRE_HOURS', '24'))

        # Application settings
        self.debug = os.getenv('DEBUG', 'false').lower() == 'true'

    def has_epa_credentials(self) -> bool:
        """Check if EPA AQS credentials are available."""
        return bool(self.epa_aqs_email and self.epa_aqs_key)

    def has_noaa_credentials(self) -> bool:
        """Check if NOAA CDO credentials are available."""
        return bool(self.noaa_cdo_token)

    def has_bts_credentials(self) -> bool:
        """Check if USDOT BTS credentials are available."""
        return bool(self.usdot_bts_api_key)

    def get_epa_aqs_config(self) -> Optional[Dict[str, str]]:
        """Get EPA AQS configuration if credentials are available."""
        if self.has_epa_credentials():
            return {
                'email': self.epa_aqs_email,
                'key': self.epa_aqs_key
            }
        return None

    def get_noaa_cdo_config(self) -> Optional[Dict[str, str]]:
        """Get NOAA CDO configuration if credentials are available."""
        if self.has_noaa_credentials():
            return {
                'token': self.noaa_cdo_token
            }
        return None

    def get_usdot_bts_config(self) -> Optional[Dict[str, str]]:
        """Get USDOT BTS configuration if credentials are available."""
        if self.has_bts_credentials():
            return {
                'api_key': self.usdot_bts_api_key
            }
        return None

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary (excluding sensitive data)."""
        return {
            'has_epa_credentials': self.has_epa_credentials(),
            'has_noaa_credentials': self.has_noaa_credentials(),
            'has_bts_credentials': self.has_bts_credentials(),
            'cache_enabled': self.cache_enabled,
            'cache_directory': self.cache_directory,
            'cache_expire_hours': self.cache_expire_hours,
            'debug': self.debug
        }


# Global configuration instance
config = Config()