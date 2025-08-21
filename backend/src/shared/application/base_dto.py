from abc import ABC
from typing import Any, Dict

from pydantic import BaseModel


class BaseDTO(BaseModel, ABC):
    class Config:
        from_attributes = True
        validate_assignment = True
        arbitrary_types_allowed = True

    def to_dict(self) -> Dict[str, Any]:
        return self.model_dump()

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BaseDTO":
        return cls(**data)
