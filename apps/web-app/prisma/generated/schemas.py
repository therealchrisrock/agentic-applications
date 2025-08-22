"""Pydantic schemas generated from Prisma schema."""
from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import Optional, List


class PostBase(BaseModel):
    """Base schema with common fields."""
    None
    name: str
    None
    None
    createdById: str


class PostCreate(PostBase):
    """Schema for creating new records."""
    pass


class PostResponse(PostBase):
    """Schema for API responses."""
    model_config = ConfigDict(from_attributes=True)

    id: int
    createdAt: datetime
    updatedAt: datetime

class AccountBase(BaseModel):
    """Base schema with common fields."""
    None
    userId: str
    type: str
    provider: str
    providerAccountId: str
    refresh_token: Optional[str] = None
    access_token: Optional[str] = None
    expires_at: Optional[int] = None
    token_type: Optional[str] = None
    scope: Optional[str] = None
    id_token: Optional[str] = None
    session_state: Optional[str] = None
    refresh_token_expires_in: Optional[int] = None


class AccountCreate(AccountBase):
    """Schema for creating new records."""
    pass


class AccountResponse(AccountBase):
    """Schema for API responses."""
    model_config = ConfigDict(from_attributes=True)

    id: str

class SessionBase(BaseModel):
    """Base schema with common fields."""
    None
    sessionToken: str
    userId: str
    expires: datetime


class SessionCreate(SessionBase):
    """Schema for creating new records."""
    pass


class SessionResponse(SessionBase):
    """Schema for API responses."""
    model_config = ConfigDict(from_attributes=True)

    id: str

class UserBase(BaseModel):
    """Base schema with common fields."""
    None
    name: Optional[str] = None
    email: Optional[str] = None
    emailVerified: Optional[datetime] = None
    image: Optional[str] = None
    accounts: List[str]
    sessions: List[str]
    posts: List[str]
    profile: Optional[str] = None
    generatedResumes: List[str]


class UserCreate(UserBase):
    """Schema for creating new records."""
    pass


class UserResponse(UserBase):
    """Schema for API responses."""
    model_config = ConfigDict(from_attributes=True)

    id: str

class VerificationTokenBase(BaseModel):
    """Base schema with common fields."""
    identifier: str
    token: str
    expires: datetime


class VerificationTokenCreate(VerificationTokenBase):
    """Schema for creating new records."""
    pass


class VerificationTokenResponse(VerificationTokenBase):
    """Schema for API responses."""
    model_config = ConfigDict(from_attributes=True)


class UserProfileBase(BaseModel):
    """Base schema with common fields."""
    None
    userId: str
    fullName: Optional[str] = None
    email: Optional[str] = None
    phoneNumber: Optional[str] = None
    location: Optional[str] = None
    website: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    summary: Optional[str] = None
    completionPercentage: int
    isCompleted: bool
    None
    None
    education: List[str]
    workExperience: List[str]
    skills: List[str]
    certifications: List[str]


class UserProfileCreate(UserProfileBase):
    """Schema for creating new records."""
    pass


class UserProfileResponse(UserProfileBase):
    """Schema for API responses."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    createdAt: datetime
    updatedAt: datetime

class EducationBase(BaseModel):
    """Base schema with common fields."""
    None
    profileId: str
    institution: str
    degree: Optional[str] = None
    fieldOfStudy: Optional[str] = None
    startDate: Optional[datetime] = None
    endDate: Optional[datetime] = None
    isCurrent: bool
    description: Optional[str] = None
    gpa: Optional[str] = None
    None
    None


class EducationCreate(EducationBase):
    """Schema for creating new records."""
    pass


class EducationResponse(EducationBase):
    """Schema for API responses."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    createdAt: datetime
    updatedAt: datetime

class WorkExperienceBase(BaseModel):
    """Base schema with common fields."""
    None
    profileId: str
    company: str
    position: str
    location: Optional[str] = None
    startDate: Optional[datetime] = None
    endDate: Optional[datetime] = None
    isCurrent: bool
    description: Optional[str] = None
    achievements: Optional[str] = None
    None
    None


class WorkExperienceCreate(WorkExperienceBase):
    """Schema for creating new records."""
    pass


class WorkExperienceResponse(WorkExperienceBase):
    """Schema for API responses."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    createdAt: datetime
    updatedAt: datetime

class SkillBase(BaseModel):
    """Base schema with common fields."""
    None
    profileId: str
    name: str
    category: str
    level: Optional[str] = None
    None
    None


class SkillCreate(SkillBase):
    """Schema for creating new records."""
    pass


class SkillResponse(SkillBase):
    """Schema for API responses."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    createdAt: datetime
    updatedAt: datetime

class CertificationBase(BaseModel):
    """Base schema with common fields."""
    None
    profileId: str
    name: str
    issuer: str
    issueDate: Optional[datetime] = None
    expirationDate: Optional[datetime] = None
    credentialId: Optional[str] = None
    credentialUrl: Optional[str] = None
    None
    None


class CertificationCreate(CertificationBase):
    """Schema for creating new records."""
    pass


class CertificationResponse(CertificationBase):
    """Schema for API responses."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    createdAt: datetime
    updatedAt: datetime

class ResumeTemplateBase(BaseModel):
    """Base schema with common fields."""
    None
    name: str
    description: str
    category: str
    blocks: str
    globalStyles: str
    isPublic: bool
    isActive: bool
    previewImageUrl: Optional[str] = None
    usageCount: int
    None
    None
    generatedResumes: List[str]


class ResumeTemplateCreate(ResumeTemplateBase):
    """Schema for creating new records."""
    pass


class ResumeTemplateResponse(ResumeTemplateBase):
    """Schema for API responses."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    createdAt: datetime
    updatedAt: datetime

class GeneratedResumeBase(BaseModel):
    """Base schema with common fields."""
    None
    userId: str
    templateId: str
    title: str
    content: str
    metadata: Optional[str] = None
    isActive: bool
    version: int
    lastExportedAt: Optional[datetime] = None
    exportCount: int
    None
    None


class GeneratedResumeCreate(GeneratedResumeBase):
    """Schema for creating new records."""
    pass


class GeneratedResumeResponse(GeneratedResumeBase):
    """Schema for API responses."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    createdAt: datetime
    updatedAt: datetime
