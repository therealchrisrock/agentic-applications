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