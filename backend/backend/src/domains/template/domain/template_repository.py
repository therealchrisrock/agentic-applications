"""
Template Repository Interface
"""
from abc import ABC, abstractmethod
from typing import List, Optional

from backend.src.domains.template.domain.template_aggregate import ResumeTemplate


class TemplateRepository(ABC):
    """Abstract repository for template persistence"""

    @abstractmethod
    async def save(self, template: ResumeTemplate) -> None:
        """Save a template"""
        pass

    @abstractmethod
    async def get_by_id(self, template_id: str) -> Optional[ResumeTemplate]:
        """Get template by ID"""
        pass

    @abstractmethod
    async def get_all_public(self) -> List[ResumeTemplate]:
        """Get all public templates"""
        pass

    @abstractmethod
    async def get_by_category(self, category: str) -> List[ResumeTemplate]:
        """Get templates by category"""
        pass

    @abstractmethod
    async def search_templates(
        self,
        query: Optional[str] = None,
        category: Optional[str] = None,
        is_public: bool = True,
        limit: int = 50,
        offset: int = 0
    ) -> List[ResumeTemplate]:
        """Search templates with filters"""
        pass

    @abstractmethod
    async def get_popular_templates(self, limit: int = 10) -> List[ResumeTemplate]:
        """Get most popular templates by usage count"""
        pass

    @abstractmethod
    async def delete(self, template_id: str) -> None:
        """Delete a template"""
        pass

    @abstractmethod
    async def exists(self, template_id: str) -> bool:
        """Check if template exists"""
        pass