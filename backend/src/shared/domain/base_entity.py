from abc import ABC
from typing import Any, Dict, Optional
from uuid import UUID, uuid4
from datetime import datetime


class BaseEntity(ABC):
    def __init__(self, entity_id: Optional[UUID] = None) -> None:
        self._id = entity_id or uuid4()
        now = datetime.utcnow()
        self._created_at = now
        self._updated_at = now

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    def update_timestamp(self) -> None:
        self._updated_at = datetime.utcnow()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, BaseEntity):
            return False
        return self._id == other._id

    def __hash__(self) -> int:
        return hash(self._id)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self._id),
            "created_at": self._created_at.isoformat(),
            "updated_at": self._updated_at.isoformat(),
        }
