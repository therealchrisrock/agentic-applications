from abc import ABC
from uuid import UUID
from typing import Optional, TypeVar, Generic

from .base_dto import BaseDTO

# Type variable for query result
TResult = TypeVar('TResult')


class BaseQuery(BaseDTO, ABC, Generic[TResult]):
    correlation_id: Optional[UUID] = None
    user_id: Optional[UUID] = None
