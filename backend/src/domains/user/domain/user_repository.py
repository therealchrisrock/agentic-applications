"""User repository interface."""

from abc import abstractmethod
from typing import Optional, List
from uuid import UUID

from src.shared.infrastructure.base_repository import BaseRepository
from src.shared.domain.specification import Specification
from .user_aggregate import User, Email


class IUserRepository(BaseRepository[User]):
    """Repository interface for User aggregate.
    
    Extends base repository with user-specific query methods.
    """
    
    @abstractmethod
    async def find_by_email(self, email: str) -> Optional[User]:
        """Find a user by email address.
        
        Args:
            email: Email address to search for
            
        Returns:
            User if found, None otherwise
        """
        pass
    
    @abstractmethod
    async def email_exists(self, email: str) -> bool:
        """Check if an email address is already registered.
        
        Args:
            email: Email address to check
            
        Returns:
            True if email exists
        """
        pass
    
    @abstractmethod
    async def find_active_users(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> List[User]:
        """Find all active users.
        
        Args:
            limit: Maximum number of results
            offset: Number of results to skip
            
        Returns:
            List of active users
        """
        pass
    
    @abstractmethod
    async def find_by_specification(
        self,
        specification: Specification[User],
        limit: int = 100,
        offset: int = 0
    ) -> List[User]:
        """Find users matching a specification.
        
        Args:
            specification: Specification to match
            limit: Maximum number of results
            offset: Number of results to skip
            
        Returns:
            List of matching users
        """
        pass
    
    @abstractmethod
    async def count_by_specification(
        self,
        specification: Specification[User]
    ) -> int:
        """Count users matching a specification.
        
        Args:
            specification: Specification to match
            
        Returns:
            Count of matching users
        """
        pass