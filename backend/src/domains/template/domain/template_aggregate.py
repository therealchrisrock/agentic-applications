"""
Template Domain - Aggregate Root
"""
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field

from src.shared.domain.base_aggregate_root import BaseAggregateRoot
from src.domains.template.domain.events import (
    TemplateCreatedEvent,
    TemplateUpdatedEvent,
    TemplateUsedEvent
)


@dataclass(frozen=True)
class BlockStyles:
    """Value object for block styling"""
    font_size: Optional[str] = None
    font_weight: Optional[str] = None
    color: Optional[str] = None
    background_color: Optional[str] = None
    padding: Optional[str] = None
    margin: Optional[str] = None
    text_align: Optional[str] = None
    line_height: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        def snake_to_camel(snake_str: str) -> str:
            components = snake_str.split('_')
            return components[0] + ''.join(word.capitalize() for word in components[1:])
        
        return {snake_to_camel(k): v for k, v in self.__dict__.items() if v is not None}


@dataclass(frozen=True)
class Block:
    """Value object representing a template block"""
    id: str
    type: str  # 'text', 'heading', 'list', 'column', 'separator'
    content: Any  # string, List[str], or List[Block]
    styles: BlockStyles
    metadata: Optional[Dict[str, Any]] = None

    def __post_init__(self):
        # Validate block type
        valid_types = {'text', 'heading', 'list', 'column', 'separator'}
        if self.type not in valid_types:
            raise ValueError(f"Invalid block type: {self.type}. Must be one of {valid_types}")
        
        # Validate content based on type
        if self.type in {'text', 'heading', 'separator'}:
            if not isinstance(self.content, str):
                raise ValueError(f"Block type '{self.type}' requires string content")
        elif self.type == 'list':
            if not isinstance(self.content, (str, list)):
                raise ValueError(f"Block type 'list' requires string or list content")
        elif self.type == 'column':
            if not isinstance(self.content, list):
                raise ValueError(f"Block type 'column' requires list of blocks as content")

    def to_dict(self) -> Dict[str, Any]:
        content = self.content
        if isinstance(self.content, list) and self.content and hasattr(self.content[0], 'to_dict'):
            content = [block.to_dict() for block in self.content]
        
        return {
            'id': self.id,
            'type': self.type,
            'content': content,
            'styles': self.styles.to_dict(),
            'metadata': self.metadata or {}
        }


@dataclass(frozen=True)
class GlobalStyles:
    """Value object for global template styling"""
    font_family: str
    primary_color: str
    secondary_color: str
    background_color: str
    text_color: str
    heading_color: str
    page_margins: str
    section_spacing: str

    def to_dict(self) -> Dict[str, Any]:
        def snake_to_camel(snake_str: str) -> str:
            components = snake_str.split('_')
            return components[0] + ''.join(word.capitalize() for word in components[1:])
        
        return {snake_to_camel(k): v for k, v in self.__dict__.items()}


class ResumeTemplate(BaseAggregateRoot):
    """Resume Template Aggregate Root"""
    
    @staticmethod
    def _generate_id() -> str:
        """Generate a unique template ID"""
        import uuid
        return f"template_{uuid.uuid4().hex[:12]}"
    
    def __init__(
        self,
        id: str,
        name: str,
        description: str,
        category: str,
        blocks: List[Block],
        global_styles: GlobalStyles,
        is_public: bool = True,
        is_active: bool = True,
        preview_image_url: Optional[str] = None,
        usage_count: int = 0,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id)
        self._name = self._validate_name(name)
        self._description = self._validate_description(description)
        self._category = self._validate_category(category)
        self._blocks = self._validate_blocks(blocks)
        self._global_styles = global_styles
        self._is_public = is_public
        self._is_active = is_active
        self._preview_image_url = preview_image_url
        self._usage_count = max(0, usage_count)
        self._created_at = created_at or datetime.utcnow()
        self._updated_at = updated_at or datetime.utcnow()

    @classmethod
    def create(
        cls,
        name: str,
        description: str,
        category: str,
        blocks: List[Block],
        global_styles: GlobalStyles,
        is_public: bool = True,
        preview_image_url: Optional[str] = None
    ) -> "ResumeTemplate":
        """Create a new resume template"""
        template_id = cls._generate_id()
        template = cls(
            id=template_id,
            name=name,
            description=description,
            category=category,
            blocks=blocks,
            global_styles=global_styles,
            is_public=is_public,
            preview_image_url=preview_image_url,
            created_at=datetime.utcnow()
        )
        
        template.add_domain_event(TemplateCreatedEvent(
            aggregate_id=template_id,
            name=name,
            category=category,
            is_public=is_public
        ))
        
        return template

    @classmethod
    def from_persistence(
        cls,
        id: str,
        name: str,
        description: str,
        category: str,
        blocks_data: List[Dict[str, Any]],
        global_styles: GlobalStyles,
        is_public: bool,
        is_active: bool,
        preview_image_url: Optional[str],
        usage_count: int,
        created_at: datetime,
        updated_at: datetime
    ) -> "ResumeTemplate":
        """Recreate template from persistence layer."""
        # Convert blocks data to Block objects
        blocks = []
        for block_data in blocks_data:
            styles = BlockStyles(**block_data.get('styles', {}))
            block = Block(
                id=block_data['id'],
                type=block_data['type'],
                content=block_data['content'],
                styles=styles,
                metadata=block_data.get('metadata')
            )
            blocks.append(block)
        
        template = cls(
            id=id,
            name=name,
            description=description,
            category=category,
            blocks=blocks,
            global_styles=global_styles,
            is_public=is_public,
            is_active=is_active,
            preview_image_url=preview_image_url,
            usage_count=usage_count,
            created_at=created_at,
            updated_at=updated_at
        )
        
        # Don't emit domain events when loading from persistence
        template.clear_domain_events()
        
        return template

    def update_template(
        self,
        name: Optional[str] = None,
        description: Optional[str] = None,
        blocks: Optional[List[Block]] = None,
        global_styles: Optional[GlobalStyles] = None,
        preview_image_url: Optional[str] = None
    ):
        """Update template properties"""
        old_name = self._name
        
        if name is not None:
            self._name = self._validate_name(name)
        if description is not None:
            self._description = self._validate_description(description)
        if blocks is not None:
            self._blocks = self._validate_blocks(blocks)
        if global_styles is not None:
            self._global_styles = global_styles
        if preview_image_url is not None:
            self._preview_image_url = preview_image_url
        
        self._updated_at = datetime.utcnow()
        
        self.add_domain_event(TemplateUpdatedEvent(
            aggregate_id=self.id,
            old_name=old_name,
            new_name=self._name,
            updated_at=self._updated_at
        ))

    def deactivate(self):
        """Deactivate the template"""
        if self._is_active:
            self._is_active = False
            self._updated_at = datetime.utcnow()

    def activate(self):
        """Activate the template"""
        if not self._is_active:
            self._is_active = True
            self._updated_at = datetime.utcnow()

    def increment_usage(self):
        """Increment template usage count"""
        self._usage_count += 1
        self._updated_at = datetime.utcnow()
        
        self.add_domain_event(TemplateUsedEvent(
            aggregate_id=self.id,
            usage_count=self._usage_count
        ))

    def make_private(self):
        """Make template private"""
        if self._is_public:
            self._is_public = False
            self._updated_at = datetime.utcnow()

    def make_public(self):
        """Make template public"""
        if not self._is_public:
            self._is_public = True
            self._updated_at = datetime.utcnow()

    # Getters
    @property
    def name(self) -> str:
        return self._name

    @property
    def description(self) -> str:
        return self._description

    @property
    def category(self) -> str:
        return self._category

    @property
    def blocks(self) -> List[Block]:
        return self._blocks.copy()

    @property
    def global_styles(self) -> GlobalStyles:
        return self._global_styles

    @property
    def is_public(self) -> bool:
        return self._is_public

    @property
    def is_active(self) -> bool:
        return self._is_active

    @property
    def preview_image_url(self) -> Optional[str]:
        return self._preview_image_url

    @property
    def usage_count(self) -> int:
        return self._usage_count

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    # Private validation methods
    def _validate_name(self, name: str) -> str:
        if not name or not name.strip():
            raise ValueError("Template name cannot be empty")
        if len(name.strip()) > 100:
            raise ValueError("Template name cannot exceed 100 characters")
        return name.strip()

    def _validate_description(self, description: str) -> str:
        if not description or not description.strip():
            raise ValueError("Template description cannot be empty")
        if len(description.strip()) > 500:
            raise ValueError("Template description cannot exceed 500 characters")
        return description.strip()

    def _validate_category(self, category: str) -> str:
        valid_categories = {'tech', 'creative', 'business', 'academic'}
        if category not in valid_categories:
            raise ValueError(f"Invalid category: {category}. Must be one of {valid_categories}")
        return category

    def _validate_blocks(self, blocks: List[Block]) -> List[Block]:
        if not blocks:
            raise ValueError("Template must have at least one block")
        if len(blocks) > 50:
            raise ValueError("Template cannot have more than 50 blocks")
        return blocks.copy()

    def to_dict(self) -> Dict[str, Any]:
        """Convert template to dictionary representation"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'blocks': [block.to_dict() for block in self.blocks],
            'global_styles': self.global_styles.to_dict(),
            'is_public': self.is_public,
            'is_active': self.is_active,
            'preview_image_url': self.preview_image_url,
            'usage_count': self.usage_count,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }