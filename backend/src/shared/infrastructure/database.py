"""Database configuration and session management."""
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from ...config.settings import get_settings
from .database_models import Base


class DatabaseManager:
    """Database connection and session management."""
    
    def __init__(self):
        self.settings = get_settings()
        self._engine = None
        self._async_session_factory = None
    
    def initialize(self):
        """Initialize database engine and session factory."""
        if self.settings.database_url.startswith("sqlite"):
            # SQLite configuration
            self._engine = create_async_engine(
                self.settings.database_url,
                echo=self.settings.database_echo,
                poolclass=NullPool,  # SQLite doesn't need connection pooling
                connect_args={"check_same_thread": False}
            )
        else:
            # PostgreSQL configuration
            self._engine = create_async_engine(
                self.settings.database_url,
                echo=self.settings.database_echo,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True,
                pool_recycle=3600
            )
        
        self._async_session_factory = async_sessionmaker(
            self._engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
    
    async def create_tables(self):
        """Create all database tables."""
        if not self._engine:
            self.initialize()
        
        async with self._engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    
    async def drop_tables(self):
        """Drop all database tables."""
        if not self._engine:
            self.initialize()
        
        async with self._engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
    
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get database session."""
        if not self._async_session_factory:
            self.initialize()
        
        async with self._async_session_factory() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()
    
    async def close(self):
        """Close database engine."""
        if self._engine:
            await self._engine.dispose()
            self._engine = None
            self._async_session_factory = None


# Global database manager instance
database_manager = DatabaseManager()


async def get_database_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for getting database session."""
    async for session in database_manager.get_session():
        yield session


async def init_database():
    """Initialize database on application startup."""
    database_manager.initialize()
    await database_manager.create_tables()


async def close_database():
    """Close database on application shutdown."""
    await database_manager.close()