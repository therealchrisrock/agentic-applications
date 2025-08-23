"""
Resume Domain - Aggregate Root
"""
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum

from src.shared.domain.base_aggregate_root import BaseAggregateRoot
from src.domains.resume.domain.events import (
    ResumeGeneratedEvent,
    ResumeUpdatedEvent,
    ResumeExportedEvent,
    ResumeDeletedEvent
)


class ResumeStatus(Enum):
    DRAFT = "draft"
    COMPLETED = "completed" 
    ARCHIVED = "archived"


class ExportFormat(Enum):
    PDF = "pdf"
    DOCX = "docx" 
    HTML = "html"
    JSON = "json"


@dataclass(frozen=True)
class ResumeMetadata:
    """Value object for resume metadata"""
    job_title: Optional[str] = None
    company: Optional[str] = None
    job_description: Optional[str] = None
    custom_notes: Optional[str] = None
    target_industry: Optional[str] = None
    experience_level: Optional[str] = None  # entry, mid, senior, executive

    def to_dict(self) -> Dict[str, Any]:
        def snake_to_camel(snake_str: str) -> str:
            components = snake_str.split('_')
            return components[0] + ''.join(word.capitalize() for word in components[1:])
        
        return {snake_to_camel(k): v for k, v in self.__dict__.items() if v is not None}


@dataclass(frozen=True)
class ResumeContent:
    """Value object containing the generated resume content"""
    structured_data: Dict[str, Any]
    rendered_blocks: List[Dict[str, Any]]
    generated_html: Optional[str] = None
    generated_css: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        def snake_to_camel(snake_str: str) -> str:
            components = snake_str.split('_')
            return components[0] + ''.join(word.capitalize() for word in components[1:])
        
        return {snake_to_camel(k): v for k, v in self.__dict__.items() if v is not None}


@dataclass(frozen=True)
class ExportRecord:
    """Value object tracking export history"""
    format: ExportFormat
    exported_at: datetime
    file_path: Optional[str] = None
    download_url: Optional[str] = None
    expires_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        def snake_to_camel(snake_str: str) -> str:
            components = snake_str.split('_')
            return components[0] + ''.join(word.capitalize() for word in components[1:])
        
        result = {}
        for k, v in self.__dict__.items():
            if v is not None:
                key = snake_to_camel(k)
                if isinstance(v, datetime):
                    result[key] = v.isoformat()
                elif isinstance(v, ExportFormat):
                    result[key] = v.value
                else:
                    result[key] = v
        return result


class Resume(BaseAggregateRoot):
    """Resume Aggregate Root"""
    
    def __init__(
        self,
        id: str,
        user_id: str,
        profile_id: str,
        template_id: str,
        title: str,
        content: ResumeContent,
        status: ResumeStatus = ResumeStatus.DRAFT,
        metadata: Optional[ResumeMetadata] = None,
        export_history: Optional[List[ExportRecord]] = None,
        is_favorite: bool = False,
        view_count: int = 0,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        super().__init__(id)
        self._user_id = user_id
        self._profile_id = profile_id
        self._template_id = template_id
        self._title = self._validate_title(title)
        self._content = content
        self._status = status
        self._metadata = metadata or ResumeMetadata()
        self._export_history = export_history or []
        self._is_favorite = is_favorite
        self._view_count = max(0, view_count)
        self._created_at = created_at or datetime.utcnow()
        self._updated_at = updated_at or datetime.utcnow()

    @classmethod
    def create(
        cls,
        user_id: str,
        profile_id: str,
        template_id: str,
        title: str,
        structured_data: Dict[str, Any],
        rendered_blocks: List[Dict[str, Any]],
        metadata: Optional[ResumeMetadata] = None,
        generated_html: Optional[str] = None,
        generated_css: Optional[str] = None
    ) -> "Resume":
        """Create a new resume from template and profile data"""
        resume_id = cls._generate_id()
        
        content = ResumeContent(
            structured_data=structured_data,
            rendered_blocks=rendered_blocks,
            generated_html=generated_html,
            generated_css=generated_css
        )
        
        resume = cls(
            id=resume_id,
            user_id=user_id,
            profile_id=profile_id,
            template_id=template_id,
            title=title,
            content=content,
            metadata=metadata,
            created_at=datetime.utcnow()
        )
        
        resume.add_domain_event(ResumeGeneratedEvent(
            aggregate_id=resume_id,
            user_id=user_id,
            template_id=template_id,
            title=title
        ))
        
        return resume

    @classmethod
    def from_persistence(
        cls,
        id: str,
        user_id: str,
        profile_id: str,
        template_id: str,
        title: str,
        content: ResumeContent,
        metadata: ResumeMetadata,
        status: ResumeStatus,
        is_favorite: bool,
        view_count: int,
        export_records: List[ExportRecord],
        created_at: datetime,
        updated_at: datetime
    ) -> "Resume":
        """Recreate resume from persistence layer"""
        resume = cls(
            id=id,
            user_id=user_id,
            profile_id=profile_id,
            template_id=template_id,
            title=title,
            content=content,
            status=status,
            metadata=metadata,
            export_history=export_records,
            is_favorite=is_favorite,
            view_count=view_count,
            created_at=created_at,
            updated_at=updated_at
        )
        
        # Don't emit domain events when loading from persistence
        resume.clear_domain_events()
        
        return resume

    def update_content(
        self,
        structured_data: Optional[Dict[str, Any]] = None,
        rendered_blocks: Optional[List[Dict[str, Any]]] = None,
        generated_html: Optional[str] = None,
        generated_css: Optional[str] = None
    ):
        """Update resume content"""
        old_title = self._title
        
        new_content = ResumeContent(
            structured_data=structured_data or self._content.structured_data,
            rendered_blocks=rendered_blocks or self._content.rendered_blocks,
            generated_html=generated_html or self._content.generated_html,
            generated_css=generated_css or self._content.generated_css
        )
        
        self._content = new_content
        self._updated_at = datetime.utcnow()
        
        self.add_domain_event(ResumeUpdatedEvent(
            aggregate_id=self.id,
            old_title=old_title,
            new_title=self._title,
            updated_at=self._updated_at
        ))

    def update_metadata(
        self,
        job_title: Optional[str] = None,
        company: Optional[str] = None,
        job_description: Optional[str] = None,
        custom_notes: Optional[str] = None,
        target_industry: Optional[str] = None,
        experience_level: Optional[str] = None
    ):
        """Update resume metadata"""
        old_title = self._title
        
        self._metadata = ResumeMetadata(
            job_title=job_title if job_title is not None else self._metadata.job_title,
            company=company if company is not None else self._metadata.company,
            job_description=job_description if job_description is not None else self._metadata.job_description,
            custom_notes=custom_notes if custom_notes is not None else self._metadata.custom_notes,
            target_industry=target_industry if target_industry is not None else self._metadata.target_industry,
            experience_level=experience_level if experience_level is not None else self._metadata.experience_level
        )
        
        self._updated_at = datetime.utcnow()
        
        self.add_domain_event(ResumeUpdatedEvent(
            aggregate_id=self.id,
            old_title=old_title,
            new_title=self._title,
            updated_at=self._updated_at
        ))

    def update_title(self, title: str):
        """Update resume title"""
        old_title = self._title
        self._title = self._validate_title(title)
        self._updated_at = datetime.utcnow()
        
        self.add_domain_event(ResumeUpdatedEvent(
            aggregate_id=self.id,
            old_title=old_title,
            new_title=self._title,
            updated_at=self._updated_at
        ))

    def mark_as_completed(self):
        """Mark resume as completed"""
        if self._status != ResumeStatus.COMPLETED:
            old_title = self._title
            self._status = ResumeStatus.COMPLETED
            self._updated_at = datetime.utcnow()
            
            self.add_domain_event(ResumeUpdatedEvent(
                aggregate_id=self.id,
                old_title=old_title,
                new_title=self._title,
                updated_at=self._updated_at
            ))

    def archive(self):
        """Archive the resume"""
        if self._status != ResumeStatus.ARCHIVED:
            old_title = self._title
            self._status = ResumeStatus.ARCHIVED
            self._updated_at = datetime.utcnow()
            
            self.add_domain_event(ResumeUpdatedEvent(
                aggregate_id=self.id,
                old_title=old_title,
                new_title=self._title,
                updated_at=self._updated_at
            ))

    def unarchive(self):
        """Unarchive the resume"""
        if self._status == ResumeStatus.ARCHIVED:
            old_title = self._title
            self._status = ResumeStatus.DRAFT
            self._updated_at = datetime.utcnow()
            
            self.add_domain_event(ResumeUpdatedEvent(
                aggregate_id=self.id,
                old_title=old_title,
                new_title=self._title,
                updated_at=self._updated_at
            ))

    def toggle_favorite(self):
        """Toggle favorite status"""
        old_title = self._title
        self._is_favorite = not self._is_favorite
        self._updated_at = datetime.utcnow()
        
        self.add_domain_event(ResumeUpdatedEvent(
            aggregate_id=self.id,
            old_title=old_title,
            new_title=self._title,
            updated_at=self._updated_at
        ))

    def increment_view_count(self):
        """Increment view count"""
        self._view_count += 1

    def add_export_record(
        self,
        format: ExportFormat,
        file_path: Optional[str] = None,
        download_url: Optional[str] = None,
        expires_at: Optional[datetime] = None
    ):
        """Add export record to history"""
        export_record = ExportRecord(
            format=format,
            exported_at=datetime.utcnow(),
            file_path=file_path,
            download_url=download_url,
            expires_at=expires_at
        )
        
        self._export_history.append(export_record)
        
        self.add_domain_event(ResumeExportedEvent(
            aggregate_id=self.id,
            format=format.value,
            exported_at=export_record.exported_at
        ))

    def create_enhanced_version(
        self,
        enhanced_content: str,
        enhancement_type: str = "ai_enhanced",
        job_description: Optional[str] = None
    ) -> "Resume":
        """Create an enhanced version of the resume"""
        enhanced_resume_id = self._generate_id()
        
        # Parse enhanced content if it's structured
        import json
        try:
            enhanced_structured_data = json.loads(enhanced_content) if enhanced_content.startswith('{') else {"enhanced_text": enhanced_content}
        except json.JSONDecodeError:
            enhanced_structured_data = {"enhanced_text": enhanced_content}
        
        enhanced_content_obj = ResumeContent(
            structured_data=enhanced_structured_data,
            rendered_blocks=self._content.rendered_blocks,
            generated_html=self._content.generated_html,
            generated_css=self._content.generated_css
        )
        
        # Update metadata with enhancement info
        enhanced_metadata = ResumeMetadata(
            job_title=self._metadata.job_title,
            company=self._metadata.company,
            job_description=job_description or self._metadata.job_description,
            custom_notes=f"{enhancement_type} version of {self._title}",
            target_industry=self._metadata.target_industry,
            experience_level=self._metadata.experience_level
        )
        
        enhanced_resume = Resume(
            id=enhanced_resume_id,
            user_id=self._user_id,
            profile_id=self._profile_id,
            template_id=self._template_id,
            title=f"{self._title} ({enhancement_type})",
            content=enhanced_content_obj,
            status=ResumeStatus.DRAFT,
            metadata=enhanced_metadata,
            created_at=datetime.utcnow()
        )
        
        enhanced_resume.add_domain_event(ResumeGeneratedEvent(
            aggregate_id=enhanced_resume_id,
            user_id=self._user_id,
            template_id=self._template_id,
            title=enhanced_resume.title
        ))
        
        return enhanced_resume

    def delete(self):
        """Mark resume for deletion"""
        self.add_domain_event(ResumeDeletedEvent(
            aggregate_id=self.id,
            user_id=self._user_id,
            title=self._title,
            deleted_at=datetime.utcnow()
        ))

    # Getters
    @property
    def user_id(self) -> str:
        return self._user_id

    @property
    def profile_id(self) -> str:
        return self._profile_id

    @property
    def template_id(self) -> str:
        return self._template_id

    @property
    def title(self) -> str:
        return self._title

    @property
    def content(self) -> ResumeContent:
        return self._content

    @property
    def status(self) -> ResumeStatus:
        return self._status

    @property
    def metadata(self) -> ResumeMetadata:
        return self._metadata

    @property
    def export_history(self) -> List[ExportRecord]:
        return self._export_history.copy()

    @property
    def is_favorite(self) -> bool:
        return self._is_favorite

    @property
    def view_count(self) -> int:
        return self._view_count

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    # Private validation methods
    def _validate_title(self, title: str) -> str:
        if not title or not title.strip():
            raise ValueError("Resume title cannot be empty")
        if len(title.strip()) > 200:
            raise ValueError("Resume title cannot exceed 200 characters")
        return title.strip()

    def to_dict(self) -> Dict[str, Any]:
        """Convert resume to dictionary representation"""
        return {
            'id': self.id,
            'userId': self.user_id,
            'profileId': self.profile_id,
            'templateId': self.template_id,
            'title': self.title,
            'content': self.content.to_dict(),
            'status': self.status.value,
            'metadata': self.metadata.to_dict(),
            'exportHistory': [record.to_dict() for record in self.export_history],
            'isFavorite': self.is_favorite,
            'viewCount': self.view_count,
            'createdAt': self.created_at.isoformat(),
            'updatedAt': self.updated_at.isoformat()
        }