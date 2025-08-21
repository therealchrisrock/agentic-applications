from typing import List, Optional
from uuid import UUID

from .base_entity import BaseEntity
from .domain_event import DomainEvent
from .exceptions import ConcurrencyException


class BaseAggregateRoot(BaseEntity):
    """Base class for aggregate roots in DDD.

    Aggregate roots are the entry point to aggregates and maintain
    consistency boundaries. They manage domain events and versioning
    for optimistic concurrency control.
    """

    def __init__(self, entity_id: Optional[UUID] = None, version: int = 0) -> None:
        super().__init__(entity_id)
        self._domain_events: List[DomainEvent] = []
        self._version = version

    @property
    def version(self) -> int:
        """Version for optimistic concurrency control."""
        return self._version

    def increment_version(self) -> None:
        """Increment version after successful persistence."""
        self._version += 1

    def check_version(self, expected_version: int) -> None:
        """Check if the aggregate version matches expected.

        Raises:
            ConcurrencyException: If versions don't match
        """
        if self._version != expected_version:
            raise ConcurrencyException(
                f"Expected version {expected_version}, but aggregate has version {self._version}"
            )

    def add_domain_event(self, domain_event: DomainEvent) -> None:
        """Add a domain event to be dispatched."""
        self._domain_events.append(domain_event)

    def remove_domain_event(self, domain_event: DomainEvent) -> None:
        """Remove a specific domain event."""
        if domain_event in self._domain_events:
            self._domain_events.remove(domain_event)

    def clear_domain_events(self) -> None:
        """Clear all pending domain events."""
        self._domain_events.clear()

    @property
    def domain_events(self) -> List[DomainEvent]:
        """Get a copy of pending domain events."""
        return self._domain_events.copy()

    def mark_events_as_committed(self) -> None:
        """Mark all events as committed after successful dispatch."""
        self.clear_domain_events()
