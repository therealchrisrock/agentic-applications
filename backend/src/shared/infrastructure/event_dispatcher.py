from abc import ABC, abstractmethod
from typing import List

from ..domain.domain_event import DomainEvent


class EventHandler(ABC):
    @abstractmethod
    async def handle(self, event: DomainEvent) -> None:
        pass


class EventDispatcher:
    def __init__(self) -> None:
        self._handlers: dict[type, List[EventHandler]] = {}

    def subscribe(self, event_type: type, handler: EventHandler) -> None:
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)

    async def dispatch(self, event: DomainEvent) -> None:
        event_type = type(event)
        if event_type in self._handlers:
            for handler in self._handlers[event_type]:
                await handler.handle(event)
