"""Command bus implementation for CQRS pattern."""

from typing import Dict, Type, Optional
from uuid import UUID
import logging

from .base_command import BaseCommand
from .base_handler import BaseCommandHandler, CommandResult
from ..domain.exceptions import DomainException

logger = logging.getLogger(__name__)


class CommandBus:
    """Command bus for routing commands to their handlers.

    Implements the mediator pattern to decouple command dispatch
    from command handling.
    """

    def __init__(self) -> None:
        self._handlers: Dict[Type[BaseCommand], BaseCommandHandler] = {}

    def register_handler(
        self, command_type: Type[BaseCommand], handler: BaseCommandHandler
    ) -> None:
        """Register a handler for a command type.

        Args:
            command_type: The type of command to handle
            handler: The handler instance
        """
        if command_type in self._handlers:
            raise ValueError(
                f"Handler already registered for command type {command_type.__name__}"
            )
        self._handlers[command_type] = handler
        logger.info(f"Registered handler for command {command_type.__name__}")

    async def execute(self, command: BaseCommand) -> CommandResult:
        """Execute a command by routing to its handler.

        Args:
            command: The command to execute

        Returns:
            CommandResult from the handler

        Raises:
            ValueError: If no handler registered for command type
            DomainException: If domain rules are violated
        """
        command_type = type(command)
        handler = self._handlers.get(command_type)

        if not handler:
            raise ValueError(
                f"No handler registered for command type {command_type.__name__}"
            )

        try:
            logger.info(
                f"Executing command {command_type.__name__} "
                f"with correlation_id={command.correlation_id}"
            )
            result = await handler.handle(command)
            logger.info(
                f"Command {command_type.__name__} executed successfully: "
                f"aggregate_id={result.aggregate_id}"
            )
            return result

        except DomainException as e:
            logger.error(
                f"Domain exception in command {command_type.__name__}: {str(e)}"
            )
            raise
        except Exception as e:
            logger.error(
                f"Unexpected error in command {command_type.__name__}: {str(e)}"
            )
            raise


# Global command bus instance
command_bus = CommandBus()
