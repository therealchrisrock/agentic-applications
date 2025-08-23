"""
Base Domain Event
"""
from abc import ABC, abstractmethod
from datetime import datetime
from dataclasses import dataclass


@dataclass(frozen=True)
class BaseDomainEvent(ABC):
    """Base class for all domain events"""
    
    @property
    @abstractmethod
    def event_type(self) -> str:
        """The type of the event"""
        pass