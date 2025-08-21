from abc import ABC, abstractmethod
from typing import Any


class BaseUnitOfWork(ABC):
    @abstractmethod
    async def __aenter__(self) -> "BaseUnitOfWork":
        pass

    @abstractmethod
    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        pass

    @abstractmethod
    async def commit(self) -> None:
        pass

    @abstractmethod
    async def rollback(self) -> None:
        pass
