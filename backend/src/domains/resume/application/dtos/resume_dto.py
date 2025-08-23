"""
Resume DTOs
"""
from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional, Dict, Any

from dataclasses import dataclass


@dataclass(frozen=True)
class ResumeMetadataDto:
    """DTO for resume metadata"""
    job_title: Optional[str] = None
    company: Optional[str] = None
    job_description: Optional[str] = None
    custom_notes: Optional[str] = None
    target_industry: Optional[str] = None
    experience_level: Optional[str] = None


@dataclass(frozen=True)
class ResumeContentDto:
    """DTO for resume content"""
    structured_data: Dict[str, Any]
    rendered_blocks: List[Dict[str, Any]]
    generated_html: Optional[str] = None
    generated_css: Optional[str] = None


@dataclass(frozen=True)
class ExportRecordDto:
    """DTO for export record"""
    format: str
    exported_at: datetime
    file_path: Optional[str] = None
    download_url: Optional[str] = None
    expires_at: Optional[datetime] = None


@dataclass(frozen=True)
class ResumeDto:
    """Complete resume DTO with all data"""
    id: str
    user_id: str
    profile_id: str
    template_id: str
    title: str
    content: ResumeContentDto
    status: str
    metadata: ResumeMetadataDto
    export_history: List[ExportRecordDto]
    is_favorite: bool
    view_count: int
    created_at: datetime
    updated_at: datetime


@dataclass(frozen=True)
class ResumePreviewDto:
    """Lightweight resume DTO for listings"""
    id: str
    user_id: str
    template_id: str
    title: str
    status: str
    is_favorite: bool
    view_count: int
    created_at: datetime
    updated_at: datetime
    job_title: Optional[str] = None
    company: Optional[str] = None


@dataclass(frozen=True)
class ResumeStatsDto:
    """DTO for resume statistics"""
    user_id: str
    total_resumes: int
    draft_count: int
    completed_count: int
    archived_count: int
    favorites_count: int
    total_views: int
    most_recent_update: Optional[datetime] = None


@dataclass(frozen=True)
class ResumeGenerationResultDto:
    """DTO for resume generation result"""
    resume_id: str
    success: bool
    message: str
    preview_data: Optional[ResumePreviewDto] = None
    errors: Optional[List[str]] = None


@dataclass(frozen=True)
class ResumeExportResultDto:
    """DTO for resume export result"""
    resume_id: str
    format: str
    success: bool
    file_path: Optional[str] = None
    download_url: Optional[str] = None
    expires_at: Optional[datetime] = None
    error_message: Optional[str] = None