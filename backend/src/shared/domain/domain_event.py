from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, ClassVar
from uuid import UUID, uuid4


@dataclass(frozen=True)
class DomainEvent(ABC):
    """Base class for domain events in DDD.

    Domain events represent something that has happened in the domain.
    They are immutable and contain all information about the event.
    """

    # Event metadata
    aggregate_id: UUID
    event_id: UUID = field(default_factory=uuid4)
    occurred_on: datetime = field(default_factory=datetime.utcnow)

    # Event type for routing and serialization
    event_type: ClassVar[str] = "DomainEvent"
    event_version: ClassVar[int] = 1

    @classmethod
    def get_event_type(cls) -> str:
        """Get the event type for routing."""
        return cls.event_type

    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary for serialization.
        
        Must be implemented by subclasses to include event-specific data.
        """
        pass
