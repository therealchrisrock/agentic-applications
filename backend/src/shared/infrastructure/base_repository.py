from abc import ABC, abstractmethod
from typing import Generic, List, Optional, TypeVar
from uuid import UUID

from ..domain.base_aggregate_root import BaseAggregateRoot

T = TypeVar("T", bound=BaseAggregateRoot)


class BaseRepository(ABC, Generic[T]):
    @abstractmethod
    async def add(self, entity: T) -> None:
        pass

    @abstractmethod
    async def get_by_id(self, entity_id: UUID) -> Optional[T]:
        pass

    @abstractmethod
    async def update(self, entity: T) -> None:
        pass

    @abstractmethod
    async def delete(self, entity_id: UUID) -> None:
        pass

    @abstractmethod
    async def list_all(self, limit: int = 100, offset: int = 0) -> List[T]:
        pass
