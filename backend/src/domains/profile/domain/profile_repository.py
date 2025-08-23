"""Profile repository interface."""

from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from .profile_aggregate import UserProfile


class ProfileRepository(ABC):
    """Repository interface for UserProfile aggregate."""
    
    @abstractmethod
    async def get_by_id(self, profile_id: UUID) -> Optional[UserProfile]:
        """Get profile by ID.
        
        Args:
            profile_id: Profile ID
            
        Returns:
            Profile if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def get_by_user_id(self, user_id: str) -> Optional[UserProfile]:
        """Get profile by user ID.
        
        Args:
            user_id: User ID
            
        Returns:
            Profile if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def save(self, profile: UserProfile) -> None:
        """Save profile.
        
        Args:
            profile: Profile to save
        """
        pass
    
    @abstractmethod
    async def delete(self, profile_id: UUID) -> None:
        """Delete profile.
        
        Args:
            profile_id: Profile ID to delete
        """
        pass