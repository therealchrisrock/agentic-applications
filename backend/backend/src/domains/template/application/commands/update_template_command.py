"""
Update Template Command
"""
from dataclasses import dataclass
from typing import List, Dict, Any, Optional

from backend.src.shared.application.base_command import BaseCommand


@dataclass(frozen=True)
class UpdateTemplateCommand(BaseCommand):
    """Command to update an existing template"""
    template_id: str
    name: Optional[str] = None
    description: Optional[str] = None
    blocks: Optional[List[Dict[str, Any]]] = None
    global_styles: Optional[Dict[str, Any]] = None
    preview_image_url: Optional[str] = None


@dataclass(frozen=True)
class IncrementTemplateUsageCommand(BaseCommand):
    """Command to increment template usage count"""
    template_id: str


@dataclass(frozen=True)
class DeactivateTemplateCommand(BaseCommand):
    """Command to deactivate a template"""
    template_id: str


@dataclass(frozen=True)
class ActivateTemplateCommand(BaseCommand):
    """Command to activate a template"""
    template_id: str