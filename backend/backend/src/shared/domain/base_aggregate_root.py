"""
Base Aggregate Root
"""
import uuid
from typing import List
from abc import ABC

from backend.src.shared.domain.base_domain_event import BaseDomainEvent


class BaseAggregateRoot(ABC):
    """Base class for all aggregate roots"""

    def __init__(self, id: str):
        self.id = id
        self._domain_events: List[BaseDomainEvent] = []

    def add_domain_event(self, event: BaseDomainEvent) -> None:
        """Add a domain event"""
        self._domain_events.append(event)

    def get_domain_events(self) -> List[BaseDomainEvent]:
        """Get all domain events"""
        return self._domain_events.copy()

    def clear_domain_events(self) -> None:
        """Clear all domain events"""
        self._domain_events.clear()

    @classmethod
    def _generate_id(cls) -> str:
        """Generate a new unique ID"""
        return str(uuid.uuid4())