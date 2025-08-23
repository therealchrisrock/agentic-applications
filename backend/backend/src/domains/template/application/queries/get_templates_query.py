"""
Template Query Objects
"""
from dataclasses import dataclass
from typing import Optional

from backend.src.shared.application.base_query import BaseQuery


@dataclass(frozen=True)
class GetTemplatesQuery(BaseQuery):
    """Query to get templates with filtering"""
    category: Optional[str] = None
    search: Optional[str] = None
    is_public: bool = True
    limit: int = 50
    offset: int = 0


@dataclass(frozen=True)
class GetTemplateByIdQuery(BaseQuery):
    """Query to get template by ID"""
    template_id: str


@dataclass(frozen=True)
class GetPopularTemplatesQuery(BaseQuery):
    """Query to get popular templates"""
    limit: int = 10


@dataclass(frozen=True)
class GetTemplatesByCategoryQuery(BaseQuery):
    """Query to get templates by category"""
    category: str
    limit: int = 50