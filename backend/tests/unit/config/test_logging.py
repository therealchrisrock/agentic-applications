import pytest
import logging
import sys
from unittest.mock import patch, MagicMock
from io import StringIO

from src.config.logging import configure_logging


class TestLoggingConfiguration:
    """Test cases for logging configuration."""

    def test_configure_logging_with_debug_enabled(self):
        """Test logging configuration with debug mode enabled."""
        with patch("src.config.logging.settings") as mock_settings:
            mock_settings.debug = True

            with patch("logging.basicConfig") as mock_basic_config:
                configure_logging()

                # Verify basicConfig was called with DEBUG level
                mock_basic_config.assert_called_once()
                call_kwargs = mock_basic_config.call_args[1]

                assert call_kwargs["level"] == logging.DEBUG
                assert "format" in call_kwargs
                assert "handlers" in call_kwargs
                assert len(call_kwargs["handlers"]) == 1
                assert call_kwargs["handlers"][0].stream == sys.stdout

    def test_configure_logging_with_debug_disabled(self):
        """Test logging configuration with debug mode disabled."""
        with patch("src.config.logging.settings") as mock_settings:
            mock_settings.debug = False

            with patch("logging.basicConfig") as mock_basic_config:
                configure_logging()

                # Verify basicConfig was called with INFO level
                mock_basic_config.assert_called_once()
                call_kwargs = mock_basic_config.call_args[1]

                assert call_kwargs["level"] == logging.INFO

    def test_configure_logging_format(self):
        """Test that logging format is properly configured."""
        with patch("src.config.logging.settings") as mock_settings:
            mock_settings.debug = False

            with patch("logging.basicConfig") as mock_basic_config:
                configure_logging()

                call_kwargs = mock_basic_config.call_args[1]
                format_string = call_kwargs["format"]

                # Verify format contains expected elements
                assert "%(asctime)s" in format_string
                assert "%(name)s" in format_string
                assert "%(levelname)s" in format_string
                assert "%(message)s" in format_string

    def test_configure_logging_handlers(self):
        """Test that stdout handler is properly configured."""
        with patch("src.config.logging.settings") as mock_settings:
            mock_settings.debug = False

            with patch("logging.basicConfig") as mock_basic_config:
                configure_logging()

                call_kwargs = mock_basic_config.call_args[1]
                handlers = call_kwargs["handlers"]

                assert len(handlers) == 1
                handler = handlers[0]
                assert isinstance(handler, logging.StreamHandler)
                assert handler.stream == sys.stdout

    def test_specific_logger_configuration(self):
        """Test that specific loggers are properly configured."""
        with patch("src.config.logging.settings") as mock_settings:
            mock_settings.debug = False
            mock_settings.database_echo = False

            with patch("logging.getLogger") as mock_get_logger:
                mock_loggers = {}
                expected_loggers = [
                    "uvicorn",
                    "uvicorn.error",
                    "uvicorn.access",
                    "sqlalchemy.engine",
                    "sqlalchemy.pool",
                    "alembic",
                    "httpx",
                    "httpcore",
                ]

                # Create mock loggers
                for logger_name in expected_loggers:
                    mock_logger = MagicMock()
                    mock_loggers[logger_name] = mock_logger

                def mock_get_logger_side_effect(name):
                    return mock_loggers.get(name, MagicMock())

                mock_get_logger.side_effect = mock_get_logger_side_effect

                configure_logging()

                # Verify specific loggers were configured
                for logger_name in expected_loggers:
                    mock_get_logger.assert_any_call(logger_name)

    def test_logger_levels_in_debug_mode(self):
        """Test logger levels when debug mode is enabled."""
        with patch("src.config.logging.settings") as mock_settings:
            mock_settings.debug = True
            mock_settings.database_echo = True

            mock_loggers = {}

            with patch("logging.getLogger") as mock_get_logger:

                def mock_get_logger_side_effect(name):
                    if name not in mock_loggers:
                        mock_loggers[name] = MagicMock()
                    return mock_loggers[name]

                mock_get_logger.side_effect = mock_get_logger_side_effect

                configure_logging()

                # Verify specific logger levels in debug mode
                assert mock_loggers["uvicorn.access"].setLevel.called
                assert mock_loggers["sqlalchemy.engine"].setLevel.called

                # In debug mode with database_echo, SQLAlchemy should be INFO level
                sqlalchemy_logger = mock_loggers["sqlalchemy.engine"]
                sqlalchemy_logger.setLevel.assert_called_with(logging.INFO)

    def test_logger_levels_in_production_mode(self):
        """Test logger levels when debug mode is disabled."""
        with patch("src.config.logging.settings") as mock_settings:
            mock_settings.debug = False
            mock_settings.database_echo = False

            mock_loggers = {}

            with patch("logging.getLogger") as mock_get_logger:

                def mock_get_logger_side_effect(name):
                    if name not in mock_loggers:
                        mock_loggers[name] = MagicMock()
                    return mock_loggers[name]

                mock_get_logger.side_effect = mock_get_logger_side_effect

                configure_logging()

                # Verify specific logger levels in production mode
                uvicorn_access_logger = mock_loggers["uvicorn.access"]
                uvicorn_access_logger.setLevel.assert_called_with(logging.WARNING)

                sqlalchemy_logger = mock_loggers["sqlalchemy.engine"]
                sqlalchemy_logger.setLevel.assert_called_with(logging.WARNING)

    def test_database_echo_affects_sqlalchemy_logging(self):
        """Test that database_echo setting affects SQLAlchemy logging."""
        # Test with database_echo enabled
        with patch("src.config.logging.settings") as mock_settings:
            mock_settings.debug = False
            mock_settings.database_echo = True

            mock_loggers = {}

            with patch("logging.getLogger") as mock_get_logger:

                def mock_get_logger_side_effect(name):
                    if name not in mock_loggers:
                        mock_loggers[name] = MagicMock()
                    return mock_loggers[name]

                mock_get_logger.side_effect = mock_get_logger_side_effect

                configure_logging()

                # SQLAlchemy should be INFO when database_echo is True
                sqlalchemy_logger = mock_loggers["sqlalchemy.engine"]
                sqlalchemy_logger.setLevel.assert_called_with(logging.INFO)

        # Test with database_echo disabled
        with patch("src.config.logging.settings") as mock_settings:
            mock_settings.debug = False
            mock_settings.database_echo = False

            mock_loggers = {}

            with patch("logging.getLogger") as mock_get_logger:

                def mock_get_logger_side_effect(name):
                    if name not in mock_loggers:
                        mock_loggers[name] = MagicMock()
                    return mock_loggers[name]

                mock_get_logger.side_effect = mock_get_logger_side_effect

                configure_logging()

                # SQLAlchemy should be WARNING when database_echo is False
                sqlalchemy_logger = mock_loggers["sqlalchemy.engine"]
                sqlalchemy_logger.setLevel.assert_called_with(logging.WARNING)

    def test_noisy_loggers_suppressed(self):
        """Test that noisy third-party loggers are suppressed."""
        with patch("src.config.logging.settings") as mock_settings:
            mock_settings.debug = False

            mock_loggers = {}

            with patch("logging.getLogger") as mock_get_logger:

                def mock_get_logger_side_effect(name):
                    if name not in mock_loggers:
                        mock_loggers[name] = MagicMock()
                    return mock_loggers[name]

                mock_get_logger.side_effect = mock_get_logger_side_effect

                configure_logging()

                # Verify noisy loggers are set to WARNING
                httpx_logger = mock_loggers["httpx"]
                httpx_logger.setLevel.assert_called_with(logging.WARNING)

                httpcore_logger = mock_loggers["httpcore"]
                httpcore_logger.setLevel.assert_called_with(logging.WARNING)

    def test_configure_logging_idempotent(self):
        """Test that configure_logging can be called multiple times safely."""
        with patch("src.config.logging.settings") as mock_settings:
            mock_settings.debug = False

            with patch("logging.basicConfig") as mock_basic_config:
                # Call configure_logging multiple times
                configure_logging()
                configure_logging()
                configure_logging()

                # basicConfig should be called each time
                assert mock_basic_config.call_count == 3

    @pytest.mark.integration
    def test_actual_logging_configuration(self):
        """Integration test for actual logging configuration."""
        # This test actually configures logging and verifies it works
        with patch("src.config.logging.settings") as mock_settings:
            mock_settings.debug = True

            # Capture logging output
            log_stream = StringIO()

            with patch("sys.stdout", log_stream):
                configure_logging()

                # Test that a log message works
                logger = logging.getLogger("test_logger")
                logger.info("Test message")

                # Note: This test verifies the configuration doesn't crash
                # Actual log output verification would require more complex setup
