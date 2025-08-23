"""
Create Template Command
"""
from dataclasses import dataclass
from typing import List, Dict, Any, Optional

from backend.src.shared.application.base_command import BaseCommand


@dataclass(frozen=True)
class CreateTemplateCommand(BaseCommand):
    """Command to create a new template"""
    name: str
    description: str
    category: str  # 'tech', 'creative', 'business', 'academic'
    blocks: List[Dict[str, Any]]  # JSON representation of blocks
    global_styles: Dict[str, Any]  # JSON representation of global styles
    is_public: bool = True
    preview_image_url: Optional[str] = None