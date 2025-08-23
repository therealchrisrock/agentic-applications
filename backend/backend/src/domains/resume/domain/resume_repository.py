"""
Resume Repository Interface
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime

from backend.src.domains.resume.domain.resume_aggregate import Resume, ResumeStatus


class ResumeRepository(ABC):
    """Abstract repository for resume persistence"""

    @abstractmethod
    async def save(self, resume: Resume) -> None:
        """Save a resume"""
        pass

    @abstractmethod
    async def get_by_id(self, resume_id: str) -> Optional[Resume]:
        """Get resume by ID"""
        pass

    @abstractmethod
    async def get_by_user_id(self, user_id: str, limit: int = 50, offset: int = 0) -> List[Resume]:
        """Get resumes by user ID with pagination"""
        pass

    @abstractmethod
    async def get_by_user_and_status(
        self, 
        user_id: str, 
        status: ResumeStatus,
        limit: int = 50, 
        offset: int = 0
    ) -> List[Resume]:
        """Get resumes by user ID and status"""
        pass

    @abstractmethod
    async def get_favorites_by_user(self, user_id: str) -> List[Resume]:
        """Get favorite resumes by user ID"""
        pass

    @abstractmethod
    async def search_resumes(
        self,
        user_id: str,
        query: Optional[str] = None,
        status: Optional[ResumeStatus] = None,
        template_id: Optional[str] = None,
        is_favorite: Optional[bool] = None,
        created_after: Optional[datetime] = None,
        created_before: Optional[datetime] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Resume]:
        """Search resumes with filters"""
        pass

    @abstractmethod
    async def get_recent_resumes(self, user_id: str, limit: int = 10) -> List[Resume]:
        """Get most recently updated resumes for a user"""
        pass

    @abstractmethod
    async def get_by_template_id(self, template_id: str, limit: int = 50) -> List[Resume]:
        """Get resumes that use a specific template"""
        pass

    @abstractmethod
    async def count_by_user(self, user_id: str) -> int:
        """Count total resumes for a user"""
        pass

    @abstractmethod
    async def count_by_user_and_status(self, user_id: str, status: ResumeStatus) -> int:
        """Count resumes by user and status"""
        pass

    @abstractmethod
    async def delete(self, resume_id: str) -> None:
        """Delete a resume"""
        pass

    @abstractmethod
    async def exists(self, resume_id: str) -> bool:
        """Check if resume exists"""
        pass

    @abstractmethod
    async def get_most_viewed(self, user_id: str, limit: int = 10) -> List[Resume]:
        """Get most viewed resumes for a user"""
        pass

    @abstractmethod
    async def get_export_history(self, resume_id: str) -> List[dict]:
        """Get export history for a resume"""
        pass