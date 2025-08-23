"""Template query definitions."""
from dataclasses import dataclass
from typing import Optional, List
from src.shared.application.base_query import BaseQuery


@dataclass
class GetTemplatesQuery(BaseQuery):
    """Query to get templates with optional filtering."""
    category: Optional[str] = None
    search_term: Optional[str] = None
    is_public: Optional[bool] = True
    is_active: Optional[bool] = True
    page: int = 1
    page_size: int = 20
    sort_by: str = "usage_count"  # usage_count, created_at, name
    sort_order: str = "desc"  # asc, desc


@dataclass
class GetTemplateByIdQuery(BaseQuery):
    """Query to get a specific template by ID."""
    template_id: str


@dataclass 
class GetTemplateCategoriesQuery(BaseQuery):
    """Query to get all available template categories."""
    include_counts: bool = False


@dataclass
class GenerateTemplatePreviewQuery(BaseQuery):
    """Query to generate a preview of a template."""
    template_id: str
    sample_data: Optional[dict] = None