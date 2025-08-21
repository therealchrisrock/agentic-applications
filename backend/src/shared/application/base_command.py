from abc import ABC
from uuid import UUID
from typing import Optional

from .base_dto import BaseDTO


class BaseCommand(BaseDTO, ABC):
    correlation_id: Optional[UUID] = None
    user_id: Optional[UUID] = None
