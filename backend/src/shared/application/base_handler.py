from abc import ABC, abstractmethod
from typing import Generic, Optional, TypeVar, Union
from uuid import UUID
from dataclasses import dataclass

from .base_command import BaseCommand
from .base_query import BaseQuery

TCommand = TypeVar("TCommand", bound=BaseCommand)
TQuery = TypeVar("TQuery", bound=BaseQuery)
TResult = TypeVar("TResult")


@dataclass(frozen=True)
class CommandResult:
    """Result of a command execution."""

    success: bool
    aggregate_id: Optional[UUID] = None
    message: Optional[str] = None
    version: Optional[int] = None


class BaseCommandHandler(ABC, Generic[TCommand]):
    """Base class for command handlers in CQRS.

    Command handlers orchestrate write operations, coordinating
    with aggregates, repositories, and domain services.
    """

    @abstractmethod
    async def handle(self, command: TCommand) -> CommandResult:
        """Handle a command and return the result.

        Args:
            command: The command to handle

        Returns:
            CommandResult with success status and aggregate ID

        Raises:
            DomainException: For domain rule violations
        """
        pass


class BaseQueryHandler(ABC, Generic[TQuery, TResult]):
    """Base class for query handlers in CQRS.

    Query handlers retrieve data for read operations,
    potentially from optimized read models.
    """

    @abstractmethod
    async def handle(self, query: TQuery) -> TResult:
        """Handle a query and return the result.

        Args:
            query: The query to handle

        Returns:
            Query result of type TResult

        Raises:
            EntityNotFoundException: If requested entity not found
        """
        pass
