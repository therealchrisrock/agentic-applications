"""Pydantic schemas generated from Prisma schema."""
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import Optional, List


# User schemas
class UserBase(BaseModel):
    """Base user schema with common fields."""
    name: Optional[str] = None
    email: Optional[str] = None
    emailVerified: Optional[datetime] = None
    image: Optional[str] = None


class UserCreate(UserBase):
    """Schema for creating new users."""
    email: str
    password: Optional[str] = None


class UserResponse(UserBase):
    """Schema for user API responses."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str


class UserUpdate(BaseModel):
    """Schema for updating users."""
    name: Optional[str] = None
    email: Optional[str] = None
    image: Optional[str] = None


# UserProfile schemas
class UserProfileBase(BaseModel):
    """Base user profile schema."""
    fullName: Optional[str] = None
    email: Optional[str] = None
    phoneNumber: Optional[str] = None
    location: Optional[str] = None
    website: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    summary: Optional[str] = None
    completionPercentage: Optional[int] = 0
    isCompleted: Optional[bool] = False


class UserProfileCreate(UserProfileBase):
    """Schema for creating user profiles."""
    userId: str


class UserProfileUpdate(UserProfileBase):
    """Schema for updating user profiles."""
    pass


class UserProfileResponse(UserProfileBase):
    """Schema for user profile API responses."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    userId: str
    createdAt: datetime
    updatedAt: datetime


# Education schemas
class EducationBase(BaseModel):
    """Base education schema."""
    institution: str
    degree: Optional[str] = None
    fieldOfStudy: Optional[str] = None
    startDate: Optional[datetime] = None
    endDate: Optional[datetime] = None
    isCurrent: Optional[bool] = False
    description: Optional[str] = None
    gpa: Optional[str] = None


class EducationCreate(EducationBase):
    """Schema for creating education records."""
    profileId: str


class EducationUpdate(EducationBase):
    """Schema for updating education records."""
    pass


class EducationResponse(EducationBase):
    """Schema for education API responses."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    profileId: str
    createdAt: datetime
    updatedAt: datetime


# WorkExperience schemas
class WorkExperienceBase(BaseModel):
    """Base work experience schema."""
    company: str
    position: str
    location: Optional[str] = None
    startDate: Optional[datetime] = None
    endDate: Optional[datetime] = None
    isCurrent: Optional[bool] = False
    description: Optional[str] = None
    achievements: Optional[str] = None  # JSON string


class WorkExperienceCreate(WorkExperienceBase):
    """Schema for creating work experience records."""
    profileId: str


class WorkExperienceUpdate(WorkExperienceBase):
    """Schema for updating work experience records."""
    pass


class WorkExperienceResponse(WorkExperienceBase):
    """Schema for work experience API responses."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    profileId: str
    createdAt: datetime
    updatedAt: datetime


# Skill schemas
class SkillBase(BaseModel):
    """Base skill schema."""
    name: str
    category: str
    level: Optional[str] = None


class SkillCreate(SkillBase):
    """Schema for creating skill records."""
    profileId: str


class SkillUpdate(SkillBase):
    """Schema for updating skill records."""
    pass


class SkillResponse(SkillBase):
    """Schema for skill API responses."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    profileId: str
    createdAt: datetime
    updatedAt: datetime


# Certification schemas
class CertificationBase(BaseModel):
    """Base certification schema."""
    name: str
    issuer: str
    issueDate: Optional[datetime] = None
    expirationDate: Optional[datetime] = None
    credentialId: Optional[str] = None
    credentialUrl: Optional[str] = None


class CertificationCreate(CertificationBase):
    """Schema for creating certification records."""
    profileId: str


class CertificationUpdate(CertificationBase):
    """Schema for updating certification records."""
    pass


class CertificationResponse(CertificationBase):
    """Schema for certification API responses."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    profileId: str
    createdAt: datetime
    updatedAt: datetime


# ResumeTemplate schemas
class ResumeTemplateBase(BaseModel):
    """Base resume template schema."""
    name: str
    description: str
    category: str
    blocks: str  # JSON string
    globalStyles: str  # JSON string
    isPublic: Optional[bool] = True
    isActive: Optional[bool] = True
    previewImageUrl: Optional[str] = None
    usageCount: Optional[int] = 0


class ResumeTemplateCreate(ResumeTemplateBase):
    """Schema for creating resume templates."""
    pass


class ResumeTemplateUpdate(BaseModel):
    """Schema for updating resume templates."""
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    blocks: Optional[str] = None
    globalStyles: Optional[str] = None
    isPublic: Optional[bool] = None
    isActive: Optional[bool] = None
    previewImageUrl: Optional[str] = None


class ResumeTemplateResponse(ResumeTemplateBase):
    """Schema for resume template API responses."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    createdAt: datetime
    updatedAt: datetime


# GeneratedResume schemas
class GeneratedResumeBase(BaseModel):
    """Base generated resume schema."""
    title: str
    content: str  # JSON string
    metadata: Optional[str] = None  # JSON string
    isActive: Optional[bool] = True
    version: Optional[int] = 1
    lastExportedAt: Optional[datetime] = None
    exportCount: Optional[int] = 0


class GeneratedResumeCreate(GeneratedResumeBase):
    """Schema for creating generated resumes."""
    userId: str
    templateId: str


class GeneratedResumeUpdate(BaseModel):
    """Schema for updating generated resumes."""
    title: Optional[str] = None
    content: Optional[str] = None
    metadata: Optional[str] = None
    isActive: Optional[bool] = None


class GeneratedResumeResponse(GeneratedResumeBase):
    """Schema for generated resume API responses."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    userId: str
    templateId: str
    createdAt: datetime
    updatedAt: datetime


# Complex response schemas with nested data
class UserProfileDetailResponse(UserProfileResponse):
    """Detailed user profile response with related data."""
    education: List[EducationResponse] = []
    workExperience: List[WorkExperienceResponse] = []
    skills: List[SkillResponse] = []
    certifications: List[CertificationResponse] = []


class UserDetailResponse(UserResponse):
    """Detailed user response with profile data."""
    profile: Optional[UserProfileDetailResponse] = None


class ResumeTemplateDetailResponse(ResumeTemplateResponse):
    """Detailed template response with usage stats."""
    pass  # Can add more detailed fields if needed


class GeneratedResumeDetailResponse(GeneratedResumeResponse):
    """Detailed generated resume response with template info."""
    template: Optional[ResumeTemplateResponse] = None