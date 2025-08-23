"""Profile DTOs for application layer."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List
from uuid import UUID


@dataclass
class PersonalInfoDto:
    """Personal information DTO."""
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone_number: Optional[str] = None
    location: Optional[str] = None
    website: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    summary: Optional[str] = None


@dataclass
class EducationDto:
    """Education DTO."""
    id: Optional[str] = None
    institution: str = ""
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    is_current: bool = False
    description: Optional[str] = None
    gpa: Optional[str] = None


@dataclass
class WorkExperienceDto:
    """Work experience DTO."""
    id: Optional[str] = None
    company: str = ""
    position: str = ""
    location: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    is_current: bool = False
    description: Optional[str] = None
    achievements: Optional[str] = None


@dataclass
class SkillDto:
    """Skill DTO."""
    id: Optional[str] = None
    name: str = ""
    category: str = "technical"  # technical, soft, language
    level: Optional[str] = None  # beginner, intermediate, advanced, expert


@dataclass
class CertificationDto:
    """Certification DTO."""
    id: Optional[str] = None
    name: str = ""
    issuer: str = ""
    issue_date: Optional[datetime] = None
    expiration_date: Optional[datetime] = None
    credential_id: Optional[str] = None
    credential_url: Optional[str] = None


@dataclass
class ProfileDto:
    """Complete profile DTO."""
    id: Optional[UUID] = None
    user_id: str = ""
    personal_info: Optional[PersonalInfoDto] = None
    education: List[EducationDto] = None
    work_experience: List[WorkExperienceDto] = None
    skills: List[SkillDto] = None
    certifications: List[CertificationDto] = None
    completion_percentage: int = 0
    is_completed: bool = False
    # Original resume metadata
    original_resume_url: Optional[str] = None
    original_resume_filename: Optional[str] = None
    original_resume_size: Optional[int] = None
    original_resume_type: Optional[str] = None
    resume_uploaded_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.personal_info is None:
            self.personal_info = PersonalInfoDto()
        if self.education is None:
            self.education = []
        if self.work_experience is None:
            self.work_experience = []
        if self.skills is None:
            self.skills = []
        if self.certifications is None:
            self.certifications = []