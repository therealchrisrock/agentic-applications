"""Get user by email query and handler."""

from typing import Optional
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from pydantic import Field

from .....shared.application.base_query import BaseQuery
from .....shared.application.base_handler import BaseQueryHandler
from .....shared.application.base_dto import BaseDTO
from .....shared.domain.exceptions import EntityNotFoundException
from ...domain.user_repository import IUserRepository


class GetUserByEmailQuery(BaseQuery):
    """Query to get a user by email address."""
    
    email: str = Field(..., description="Email address to search for")


@dataclass
class UserDTO(BaseDTO):
    """Data transfer object for User information."""
    
    id: UUID
    email: str
    first_name: str
    last_name: str
    full_name: str
    phone: Optional[str]
    location: Optional[str]
    bio: Optional[str]
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: datetime
    
    @classmethod
    def from_aggregate(cls, user) -> "UserDTO":
        """Create DTO from User aggregate.
        
        Args:
            user: User aggregate
            
        Returns:
            UserDTO instance
        """
        return cls(
            id=user.id,
            email=user.email,
            first_name=user.profile.first_name,
            last_name=user.profile.last_name,
            full_name=user.profile.full_name,
            phone=user.profile.phone,
            location=user.profile.location,
            bio=user.profile.bio,
            is_active=user.is_active,
            is_verified=user.is_verified,
            created_at=user.created_at,
            updated_at=user.updated_at
        )


class GetUserByEmailQueryHandler(BaseQueryHandler[GetUserByEmailQuery, UserDTO]):
    """Handler for getting user by email.
    
    Retrieves user information from read model.
    """
    
    def __init__(self, user_repository: IUserRepository) -> None:
        self._user_repository = user_repository
    
    async def handle(self, query: GetUserByEmailQuery) -> UserDTO:
        """Handle get user by email query.
        
        Args:
            query: Get user query
            
        Returns:
            UserDTO with user information
            
        Raises:
            EntityNotFoundException: If user not found
        """
        user = await self._user_repository.find_by_email(query.email)
        
        if not user:
            raise EntityNotFoundException(
                f"User with email {query.email} not found"
            )
        
        return UserDTO.from_aggregate(user)