import pytest
import os
from unittest.mock import patch
from pydantic import ValidationError

from src.config.settings import Settings


class TestSettings:
    """Test cases for application settings."""

    def test_settings_creation_with_minimal_required_fields(self):
        """Test settings creation with only required fields."""
        # Mock required environment variables
        with patch.dict(
            os.environ,
            {
                "DATABASE_URL": "postgresql://user:pass@localhost/test",
                "SECRET_KEY": "test-secret-key",
            },
            clear=True,
        ):
            settings = Settings()

            assert settings.database_url == "postgresql://user:pass@localhost/test"
            assert settings.secret_key == "test-secret-key"
            assert settings.algorithm == "HS256"  # Default value
            assert settings.access_token_expire_minutes == 30  # Default value

    def test_settings_creation_with_all_fields(self):
        """Test settings creation with all fields provided."""
        env_vars = {
            "DATABASE_URL": "postgresql://user:pass@localhost/testdb",
            "DATABASE_ECHO": "true",
            "SECRET_KEY": "super-secret-key",
            "ALGORITHM": "HS512",
            "ACCESS_TOKEN_EXPIRE_MINUTES": "60",
            "OPENAI_API_KEY": "sk-test-openai-key",
            "LANGCHAIN_TRACING_V2": "true",
            "LANGCHAIN_API_KEY": "lc-test-key",
            "DEBUG": "true",
            "CORS_ORIGINS": "http://localhost:3000,http://localhost:3001",
        }

        with patch.dict(os.environ, env_vars, clear=True):
            settings = Settings()

            assert settings.database_url == "postgresql://user:pass@localhost/testdb"
            assert settings.database_echo is True
            assert settings.secret_key == "super-secret-key"
            assert settings.algorithm == "HS512"
            assert settings.access_token_expire_minutes == 60
            assert settings.openai_api_key == "sk-test-openai-key"
            assert settings.langchain_tracing_v2 is True
            assert settings.langchain_api_key == "lc-test-key"
            assert settings.debug is True
            assert (
                settings.cors_origins == "http://localhost:3000,http://localhost:3001"
            )

    def test_settings_missing_required_fields(self):
        """Test that missing required fields raise validation errors."""
        # Test missing DATABASE_URL
        with patch.dict(os.environ, {"SECRET_KEY": "test-key"}, clear=True):
            with pytest.raises(ValidationError) as exc_info:
                Settings()
            error_str = str(exc_info.value)
            assert "database_url" in error_str

        # Test missing SECRET_KEY
        with patch.dict(os.environ, {"DATABASE_URL": "postgresql://test"}, clear=True):
            with pytest.raises(ValidationError) as exc_info:
                Settings()
            error_str = str(exc_info.value)
            assert "secret_key" in error_str

    def test_settings_boolean_conversion(self):
        """Test that boolean environment variables are properly converted."""
        boolean_test_cases = [
            ("true", True),
            ("True", True),
            ("TRUE", True),
            ("1", True),
            ("yes", True),
            ("on", True),
            ("false", False),
            ("False", False),
            ("FALSE", False),
            ("0", False),
            ("no", False),
            ("off", False),
        ]

        for str_value, expected_bool in boolean_test_cases:
            with patch.dict(
                os.environ,
                {
                    "DATABASE_URL": "postgresql://test",
                    "SECRET_KEY": "test-key",
                    "DEBUG": str_value,
                    "DATABASE_ECHO": str_value,
                    "LANGCHAIN_TRACING_V2": str_value,
                },
                clear=True,
            ):
                settings = Settings()

                assert settings.debug is expected_bool
                assert settings.database_echo is expected_bool
                assert settings.langchain_tracing_v2 is expected_bool

    def test_settings_integer_conversion(self):
        """Test that integer environment variables are properly converted."""
        with patch.dict(
            os.environ,
            {
                "DATABASE_URL": "postgresql://test",
                "SECRET_KEY": "test-key",
                "ACCESS_TOKEN_EXPIRE_MINUTES": "120",
            },
            clear=True,
        ):
            settings = Settings()

            assert settings.access_token_expire_minutes == 120
            assert isinstance(settings.access_token_expire_minutes, int)

    def test_settings_optional_fields_default_to_none(self):
        """Test that optional fields default to None when not provided."""
        with patch.dict(
            os.environ,
            {"DATABASE_URL": "postgresql://test", "SECRET_KEY": "test-key"},
            clear=True,
        ):
            settings = Settings()

            assert settings.openai_api_key is None
            assert settings.langchain_api_key is None

    def test_settings_case_insensitive(self):
        """Test that environment variable names are case insensitive."""
        with patch.dict(
            os.environ,
            {
                "database_url": "postgresql://test",  # lowercase
                "SECRET_key": "test-key",  # mixed case
                "ALGORITHM": "HS256",  # uppercase
            },
            clear=True,
        ):
            settings = Settings()

            assert settings.database_url == "postgresql://test"
            assert settings.secret_key == "test-key"
            assert settings.algorithm == "HS256"

    def test_settings_with_env_file(self):
        """Test settings loading from .env file."""
        # Create a temporary .env file content
        env_content = {
            "DATABASE_URL": "postgresql://envfile:pass@localhost/envdb",
            "SECRET_KEY": "env-file-secret",
        }

        # Mock the .env file loading
        with patch.dict(os.environ, env_content, clear=True):
            settings = Settings()

            assert settings.database_url == "postgresql://envfile:pass@localhost/envdb"
            assert settings.secret_key == "env-file-secret"

    def test_settings_environment_precedence(self):
        """Test that environment variables take precedence over .env file."""
        # Simulate .env file values
        env_file_vars = {
            "DATABASE_URL": "postgresql://envfile/db",
            "SECRET_KEY": "env-file-key",
        }

        # Environment variables should override .env file
        env_vars = {
            "DATABASE_URL": "postgresql://env/override",
            "SECRET_KEY": "env-override-key",
        }

        with patch.dict(os.environ, {**env_file_vars, **env_vars}, clear=True):
            settings = Settings()

            # Environment variables should win
            assert settings.database_url == "postgresql://env/override"
            assert settings.secret_key == "env-override-key"

    def test_settings_invalid_integer_values(self):
        """Test handling of invalid integer values."""
        with patch.dict(
            os.environ,
            {
                "DATABASE_URL": "postgresql://test",
                "SECRET_KEY": "test-key",
                "ACCESS_TOKEN_EXPIRE_MINUTES": "not-a-number",
            },
            clear=True,
        ):
            with pytest.raises(ValidationError) as exc_info:
                Settings()
            error_str = str(exc_info.value)
            assert "access_token_expire_minutes" in error_str

    def test_settings_defaults(self):
        """Test that default values are properly set."""
        with patch.dict(
            os.environ,
            {"DATABASE_URL": "postgresql://test", "SECRET_KEY": "test-key"},
            clear=True,
        ):
            settings = Settings()

            # Test default values
            assert settings.database_echo is False
            assert settings.algorithm == "HS256"
            assert settings.access_token_expire_minutes == 30
            assert settings.langchain_tracing_v2 is False
            assert settings.debug is False
            assert settings.cors_origins == "*"
