"""Query bus implementation for CQRS pattern."""

from typing import Dict, Type, Any, TypeVar
import logging

from .base_query import BaseQuery
from .base_handler import BaseQueryHandler
from ..domain.exceptions import EntityNotFoundException

logger = logging.getLogger(__name__)

TResult = TypeVar("TResult")


class QueryBus:
    """Query bus for routing queries to their handlers.

    Implements the mediator pattern to decouple query dispatch
    from query handling.
    """

    def __init__(self) -> None:
        self._handlers: Dict[Type[BaseQuery], BaseQueryHandler] = {}

    def register_handler(
        self, query_type: Type[BaseQuery], handler: BaseQueryHandler
    ) -> None:
        """Register a handler for a query type.

        Args:
            query_type: The type of query to handle
            handler: The handler instance
        """
        if query_type in self._handlers:
            raise ValueError(
                f"Handler already registered for query type {query_type.__name__}"
            )
        self._handlers[query_type] = handler
        logger.info(f"Registered handler for query {query_type.__name__}")

    async def execute(self, query: BaseQuery) -> Any:
        """Execute a query by routing to its handler.

        Args:
            query: The query to execute

        Returns:
            Query result from the handler

        Raises:
            ValueError: If no handler registered for query type
            EntityNotFoundException: If requested entity not found
        """
        query_type = type(query)
        handler = self._handlers.get(query_type)

        if not handler:
            raise ValueError(
                f"No handler registered for query type {query_type.__name__}"
            )

        try:
            logger.debug(
                f"Executing query {query_type.__name__} "
                f"with correlation_id={query.correlation_id}"
            )
            result = await handler.handle(query)
            logger.debug(f"Query {query_type.__name__} executed successfully")
            return result

        except EntityNotFoundException as e:
            logger.warning(f"Entity not found in query {query_type.__name__}: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error in query {query_type.__name__}: {str(e)}")
            raise


# Global query bus instance
query_bus = QueryBus()
