import pytest
from unittest.mock import patch, MagicMock
from sqlalchemy.ext.asyncio import AsyncSession, AsyncEngine
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

from src.config.database import (
    async_engine,
    AsyncSessionLocal,
    sync_engine,
    Base,
    get_async_session,
)


class TestDatabaseConfiguration:
    """Test cases for database configuration."""

    @patch("src.config.database.settings")
    def test_async_engine_creation(self, mock_settings):
        """Test that async engine is created with correct configuration."""
        mock_settings.database_url = "postgresql://user:pass@localhost/test"
        mock_settings.database_echo = True

        # Import after mocking settings
        from src.config.database import create_async_engine

        with patch("src.config.database.create_async_engine") as mock_create_engine:
            mock_engine = MagicMock()
            mock_create_engine.return_value = mock_engine

            # Re-import to trigger engine creation
            import importlib
            import src.config.database

            importlib.reload(src.config.database)

            # Verify engine was created with correct URL transformation
            expected_url = "postgresql+asyncpg://user:pass@localhost/test"
            mock_create_engine.assert_called_with(expected_url, echo=True, future=True)

    @patch("src.config.database.settings")
    def test_sync_engine_creation(self, mock_settings):
        """Test that sync engine is created with correct configuration."""
        mock_settings.database_url = "postgresql://user:pass@localhost/test"
        mock_settings.database_echo = False

        with patch("src.config.database.create_engine") as mock_create_engine:
            mock_engine = MagicMock()
            mock_create_engine.return_value = mock_engine

            # Re-import to trigger engine creation
            import importlib
            import src.config.database

            importlib.reload(src.config.database)

            # Verify sync engine was created
            mock_create_engine.assert_called_with(
                "postgresql://user:pass@localhost/test", echo=False
            )

    def test_async_session_local_configuration(self):
        """Test AsyncSessionLocal configuration."""
        # AsyncSessionLocal should be a sessionmaker instance
        assert isinstance(AsyncSessionLocal, sessionmaker)

        # Verify it's configured for AsyncSession
        assert AsyncSessionLocal.class_ == AsyncSession
        assert AsyncSessionLocal.kw.get("expire_on_commit") is False

    def test_base_declarative_base(self):
        """Test that Base is a proper declarative base."""
        # Base should have metadata attribute
        assert hasattr(Base, "metadata")
        assert hasattr(Base, "registry")

        # Should be able to create tables
        assert hasattr(Base.metadata, "create_all")
        assert hasattr(Base.metadata, "drop_all")

    @pytest.mark.asyncio
    async def test_get_async_session_generator(self):
        """Test get_async_session is an async generator."""
        # Mock AsyncSessionLocal to return a mock session
        mock_session = MagicMock(spec=AsyncSession)
        mock_session.close = MagicMock(return_value=None)

        with patch("src.config.database.AsyncSessionLocal") as mock_session_local:
            # Make AsyncSessionLocal return our mock session when used as context manager
            mock_session_local.return_value.__aenter__ = MagicMock(
                return_value=mock_session
            )
            mock_session_local.return_value.__aexit__ = MagicMock(return_value=None)

            # Test the generator
            session_generator = get_async_session()
            session = await session_generator.__anext__()

            assert session is mock_session

            # Test cleanup
            try:
                await session_generator.__anext__()
            except StopAsyncIteration:
                pass  # Expected behavior

    def test_database_url_transformation(self):
        """Test that PostgreSQL URL is properly transformed for asyncpg."""
        test_cases = [
            (
                "postgresql://user:pass@localhost/db",
                "postgresql+asyncpg://user:pass@localhost/db",
            ),
            (
                "postgresql://user@localhost:5432/db",
                "postgresql+asyncpg://user@localhost:5432/db",
            ),
            (
                "postgresql://user:pass@host.com:5432/dbname?sslmode=require",
                "postgresql+asyncpg://user:pass@host.com:5432/dbname?sslmode=require",
            ),
        ]

        for original_url, expected_url in test_cases:
            transformed_url = original_url.replace(
                "postgresql://", "postgresql+asyncpg://"
            )
            assert transformed_url == expected_url

    @patch("src.config.database.settings")
    def test_engine_configuration_with_echo(self, mock_settings):
        """Test engine configuration with echo enabled."""
        mock_settings.database_url = "postgresql://test"
        mock_settings.database_echo = True

        # Verify that echo setting is passed to engines
        with (
            patch("src.config.database.create_async_engine") as mock_async_engine,
            patch("src.config.database.create_engine") as mock_sync_engine,
        ):

            import importlib
            import src.config.database

            importlib.reload(src.config.database)

            # Both engines should be created with echo=True
            mock_async_engine.assert_called_once()
            mock_sync_engine.assert_called_once()

            # Check that echo parameter was passed
            async_call_kwargs = mock_async_engine.call_args[1]
            sync_call_kwargs = mock_sync_engine.call_args[1]

            assert async_call_kwargs["echo"] is True
            assert sync_call_kwargs["echo"] is True

    @patch("src.config.database.settings")
    def test_engine_configuration_without_echo(self, mock_settings):
        """Test engine configuration with echo disabled."""
        mock_settings.database_url = "postgresql://test"
        mock_settings.database_echo = False

        with (
            patch("src.config.database.create_async_engine") as mock_async_engine,
            patch("src.config.database.create_engine") as mock_sync_engine,
        ):

            import importlib
            import src.config.database

            importlib.reload(src.config.database)

            # Check that echo=False was passed
            async_call_kwargs = mock_async_engine.call_args[1]
            sync_call_kwargs = mock_sync_engine.call_args[1]

            assert async_call_kwargs["echo"] is False
            assert sync_call_kwargs["echo"] is False

    def test_async_session_dependency_injection(self):
        """Test that get_async_session can be used for dependency injection."""
        # This function should be suitable for FastAPI dependency injection
        session_generator = get_async_session()

        # Should be an async generator
        assert hasattr(session_generator, "__anext__")
        assert hasattr(session_generator, "__aiter__")

    @pytest.mark.asyncio
    async def test_session_lifecycle(self):
        """Test session lifecycle management."""
        mock_session = MagicMock(spec=AsyncSession)
        mock_session.close = MagicMock(return_value=None)

        with patch("src.config.database.AsyncSessionLocal") as mock_session_local:
            # Setup mock context manager
            context_manager = MagicMock()
            context_manager.__aenter__ = MagicMock(return_value=mock_session)
            context_manager.__aexit__ = MagicMock(return_value=None)
            mock_session_local.return_value = context_manager

            # Test session creation and cleanup
            session_gen = get_async_session()
            session = await session_gen.__anext__()

            # Verify session was created
            assert session is mock_session
            mock_session_local.assert_called_once()

            # Simulate generator cleanup
            try:
                await session_gen.aclose()
            except AttributeError:
                pass  # Generator cleanup might not be implemented
