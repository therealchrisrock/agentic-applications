"""
Resume Command Objects
"""
from dataclasses import dataclass
from typing import Optional, Dict, Any, List

from dataclasses import dataclass


@dataclass(frozen=True)
class GenerateResumeCommand:
    """Command to generate a new resume from template and profile"""
    user_id: str
    profile_id: str
    template_id: str
    title: str
    job_title: Optional[str] = None
    company: Optional[str] = None
    job_description: Optional[str] = None
    custom_notes: Optional[str] = None
    target_industry: Optional[str] = None
    experience_level: Optional[str] = None
    customizations: Optional[Dict[str, Any]] = None


@dataclass(frozen=True)
class UpdateResumeCommand:
    """Command to update resume content"""
    resume_id: str
    user_id: str
    structured_data: Optional[Dict[str, Any]] = None
    rendered_blocks: Optional[List[Dict[str, Any]]] = None
    generated_html: Optional[str] = None
    generated_css: Optional[str] = None


@dataclass(frozen=True)
class UpdateResumeMetadataCommand:
    """Command to update resume metadata"""
    resume_id: str
    user_id: str
    job_title: Optional[str] = None
    company: Optional[str] = None
    job_description: Optional[str] = None
    custom_notes: Optional[str] = None
    target_industry: Optional[str] = None
    experience_level: Optional[str] = None


@dataclass(frozen=True)
class UpdateResumeTitleCommand:
    """Command to update resume title"""
    resume_id: str
    user_id: str
    title: str


@dataclass(frozen=True)
class ChangeResumeStatusCommand:
    """Command to change resume status"""
    resume_id: str
    user_id: str
    status: str  # draft, completed, archived


@dataclass(frozen=True)
class ToggleResumeFavoriteCommand:
    """Command to toggle resume favorite status"""
    resume_id: str
    user_id: str


@dataclass(frozen=True)
class ExportResumeCommand:
    """Command to export resume in specified format"""
    resume_id: str
    user_id: str
    format: str  # pdf, docx, html, json
    include_private_notes: bool = False
    custom_filename: Optional[str] = None


@dataclass(frozen=True)
class DeleteResumeCommand:
    """Command to delete a resume"""
    resume_id: str
    user_id: str


@dataclass(frozen=True)
class CloneResumeCommand:
    """Command to clone an existing resume"""
    source_resume_id: str
    user_id: str
    new_title: str
    clone_metadata: bool = True


@dataclass(frozen=True)
class ShareResumeCommand:
    """Command to share resume"""
    resume_id: str
    user_id: str
    share_method: str  # email, link, social
    shared_with: str  # email address or platform
    include_contact_info: bool = True
    custom_message: Optional[str] = None


@dataclass(frozen=True)
class RegenerateResumeCommand:
    """Command to regenerate resume from updated profile data"""
    resume_id: str
    user_id: str
    template_id: Optional[str] = None  # Use different template if provided
    preserve_customizations: bool = True