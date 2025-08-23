"""Get profile queries."""

from dataclasses import dataclass
from typing import Optional
from uuid import UUID
from .....shared.application.base_query import BaseQuery
from ..dtos.profile_dto import ProfileDto


@dataclass
class GetProfileByIdQuery(BaseQuery[Optional[ProfileDto]]):
    """Query to get profile by ID."""
    
    profile_id: UUID


@dataclass 
class GetProfileByUserIdQuery(BaseQuery[Optional[ProfileDto]]):
    """Query to get profile by user ID."""
    
    user_id: str