"""
Template Data Transfer Objects
"""
from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Any, Optional


@dataclass(frozen=True)
class TemplateDto:
    """Template DTO for application layer"""
    id: str
    name: str
    description: str
    category: str
    blocks: List[Dict[str, Any]]
    global_styles: Dict[str, Any]
    is_public: bool
    is_active: bool
    preview_image_url: Optional[str]
    usage_count: int
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class TemplatePreviewDto:
    """Lightweight template DTO for previews"""
    id: str
    name: str
    description: str
    category: str
    preview_image_url: Optional[str]
    usage_count: int
    is_public: bool
    is_active: bool
    created_at: datetime


@dataclass
class TemplateListDTO:
    """DTO for paginated template list."""
    templates: List[TemplateDto]
    total: int
    page: int
    page_size: int
    total_pages: int


@dataclass
class TemplateCategoryDTO:
    """DTO for template category."""
    value: str
    label: str
    description: str
    template_count: Optional[int] = None


@dataclass
class TemplatePreviewDTO:
    """DTO for template preview with sample data."""
    template_id: str
    name: str
    filled_blocks: List[Dict[str, Any]]
    sample_data: Dict[str, Any]