"""SQLAlchemy Unit of Work implementation."""

from typing import Any, Optional, Type, Dict
from contextlib import asynccontextmanager
import logging

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from .unit_of_work import BaseUnitOfWork
from .event_dispatcher import EventDispatcher
from .base_repository import BaseRepository
from ..domain.base_aggregate_root import BaseAggregateRoot

logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    """SQLAlchemy declarative base for all models."""
    pass


class SQLAlchemyUnitOfWork(BaseUnitOfWork):
    """Unit of Work implementation using SQLAlchemy.
    
    Manages database transactions and coordinates domain event dispatch
    within transaction boundaries.
    """
    
    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        event_dispatcher: Optional[EventDispatcher] = None
    ) -> None:
        self._session_factory = session_factory
        self._event_dispatcher = event_dispatcher
        self._session: Optional[AsyncSession] = None
        self._repositories: Dict[Type, BaseRepository] = {}
        self._committed_aggregates: list[BaseAggregateRoot] = []
    
    @property
    def session(self) -> AsyncSession:
        """Get the current database session.
        
        Raises:
            RuntimeError: If accessed outside of context manager
        """
        if not self._session:
            raise RuntimeError("No active database session. Use async with statement.")
        return self._session
    
    def register_repository(
        self,
        aggregate_type: Type[BaseAggregateRoot],
        repository: BaseRepository
    ) -> None:
        """Register a repository for an aggregate type.
        
        Args:
            aggregate_type: The aggregate root type
            repository: The repository instance
        """
        self._repositories[aggregate_type] = repository
        if hasattr(repository, 'set_session'):
            repository.set_session(self.session)
    
    def get_repository(self, aggregate_type: Type[BaseAggregateRoot]) -> BaseRepository:
        """Get a repository for an aggregate type.
        
        Args:
            aggregate_type: The aggregate root type
            
        Returns:
            The registered repository
            
        Raises:
            ValueError: If no repository registered for type
        """
        repo = self._repositories.get(aggregate_type)
        if not repo:
            raise ValueError(f"No repository registered for {aggregate_type.__name__}")
        return repo
    
    async def __aenter__(self) -> "SQLAlchemyUnitOfWork":
        """Enter the unit of work context."""
        self._session = self._session_factory()
        self._committed_aggregates = []
        
        # Set session on all registered repositories
        for repo in self._repositories.values():
            if hasattr(repo, 'set_session'):
                repo.set_session(self._session)
        
        logger.debug("Started new unit of work")
        return self
    
    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        \"\"\"Exit the unit of work context.
        
        Automatically rolls back on exception, commits otherwise.
        \"\"\"
        if exc_type:
            await self.rollback()
            logger.warning(f"Rolled back unit of work due to exception: {exc_val}")
        else:
            try:
                await self.commit()
            except Exception:
                await self.rollback()
                raise
        finally:
            await self._session.close()
            self._session = None
            logger.debug("Closed unit of work")
    
    async def commit(self) -> None:
        \"\"\"Commit the transaction and dispatch domain events.
        
        Events are only dispatched after successful database commit.
        \"\"\"
        try:
            # Flush changes to database
            await self._session.flush()
            
            # Collect all domain events from tracked aggregates
            events_to_dispatch = []
            for repo in self._repositories.values():
                if hasattr(repo, 'get_tracked_aggregates'):
                    for aggregate in repo.get_tracked_aggregates():
                        events_to_dispatch.extend(aggregate.domain_events)
                        self._committed_aggregates.append(aggregate)
            
            # Commit the transaction
            await self._session.commit()
            logger.info(f"Committed transaction with {len(events_to_dispatch)} events")
            
            # Dispatch events after successful commit
            if self._event_dispatcher and events_to_dispatch:
                for event in events_to_dispatch:
                    try:
                        await self._event_dispatcher.dispatch(event)
                    except Exception as e:
                        # Log but don't fail - events are already committed
                        logger.error(f"Failed to dispatch event {event}: {e}")
            
            # Clear events from aggregates
            for aggregate in self._committed_aggregates:
                aggregate.mark_events_as_committed()
                aggregate.increment_version()
                
        except Exception as e:
            logger.error(f"Failed to commit unit of work: {e}")
            raise
    
    async def rollback(self) -> None:
        \"\"\"Rollback the transaction.\"\"\"
        if self._session:
            await self._session.rollback()
            
            # Clear events from all tracked aggregates
            for repo in self._repositories.values():
                if hasattr(repo, 'get_tracked_aggregates'):
                    for aggregate in repo.get_tracked_aggregates():
                        aggregate.clear_domain_events()
            
            logger.info("Rolled back transaction")


@asynccontextmanager
async def create_unit_of_work(
    database_url: str,
    event_dispatcher: Optional[EventDispatcher] = None
) -> SQLAlchemyUnitOfWork:
    \"\"\"Create a unit of work with database connection.
    
    Args:
        database_url: Database connection URL
        event_dispatcher: Optional event dispatcher
        
    Yields:
        Configured unit of work
    \"\"\"
    engine = create_async_engine(database_url, echo=False)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    
    uow = SQLAlchemyUnitOfWork(session_factory, event_dispatcher)
    async with uow as unit:
        yield unit