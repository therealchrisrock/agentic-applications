"""SQLAlchemy models generated from Prisma schema."""
from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text, ForeignKey, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from typing import Optional, List


class Base(DeclarativeBase):
    pass


class Post(Base):
    __tablename__ = "post"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    createdAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    createdBy: Mapped[Optional["User"]] = relationship()
    createdById: Mapped[str] = mapped_column(String, nullable=False)

    __table_args__ = (Index("idx_post_name", name),)

class Account(Base):
    __tablename__ = "account"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    userId: Mapped[str] = mapped_column(String, nullable=False)
    type: Mapped[str] = mapped_column(String, nullable=False)
    provider: Mapped[str] = mapped_column(String, nullable=False)
    providerAccountId: Mapped[str] = mapped_column(String, nullable=False)
    refresh_token: Mapped[Optional[str]] = mapped_column(String)
    access_token: Mapped[Optional[str]] = mapped_column(String)
    expires_at: Mapped[Optional[int]] = mapped_column(Integer)
    token_type: Mapped[Optional[str]] = mapped_column(String)
    scope: Mapped[Optional[str]] = mapped_column(String)
    id_token: Mapped[Optional[str]] = mapped_column(String)
    session_state: Mapped[Optional[str]] = mapped_column(String)
    user: Mapped[Optional["User"]] = relationship()
    refresh_token_expires_in: Mapped[Optional[int]] = mapped_column(Integer)

class Session(Base):
    __tablename__ = "session"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    sessionToken: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    userId: Mapped[str] = mapped_column(String, nullable=False)
    expires: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    user: Mapped[Optional["User"]] = relationship()

class User(Base):
    __tablename__ = "user"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[Optional[str]] = mapped_column(String)
    email: Mapped[Optional[str]] = mapped_column(String, unique=True)
    emailVerified: Mapped[Optional[datetime]] = mapped_column(DateTime)
    image: Mapped[Optional[str]] = mapped_column(String)
    accounts: Mapped[str] = mapped_column(String, nullable=False)
    sessions: Mapped[str] = mapped_column(String, nullable=False)
    posts: Mapped[str] = mapped_column(String, nullable=False)
    profile: Mapped[Optional[str]] = mapped_column(String)
    generatedResumes: Mapped[str] = mapped_column(String, nullable=False)

class VerificationToken(Base):
    __tablename__ = "verification_token"

    identifier: Mapped[str] = mapped_column(String, nullable=False)
    token: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    expires: Mapped[datetime] = mapped_column(DateTime, nullable=False)

class UserProfile(Base):
    __tablename__ = "user_profile"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    userId: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    user: Mapped[Optional["User"]] = relationship()
    fullName: Mapped[Optional[str]] = mapped_column(String)
    email: Mapped[Optional[str]] = mapped_column(String)
    phoneNumber: Mapped[Optional[str]] = mapped_column(String)
    location: Mapped[Optional[str]] = mapped_column(String)
    website: Mapped[Optional[str]] = mapped_column(String)
    linkedin: Mapped[Optional[str]] = mapped_column(String)
    github: Mapped[Optional[str]] = mapped_column(String)
    summary: Mapped[Optional[str]] = mapped_column(String)
    completionPercentage: Mapped[int] = mapped_column(Integer, nullable=False)
    isCompleted: Mapped[bool] = mapped_column(Boolean, nullable=False)
    createdAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    education: Mapped[str] = mapped_column(String, nullable=False)
    workExperience: Mapped[str] = mapped_column(String, nullable=False)
    skills: Mapped[str] = mapped_column(String, nullable=False)
    certifications: Mapped[str] = mapped_column(String, nullable=False)

class Education(Base):
    __tablename__ = "education"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    profileId: Mapped[str] = mapped_column(String, nullable=False)
    profile: Mapped[Optional["UserProfile"]] = relationship()
    institution: Mapped[str] = mapped_column(String, nullable=False)
    degree: Mapped[Optional[str]] = mapped_column(String)
    fieldOfStudy: Mapped[Optional[str]] = mapped_column(String)
    startDate: Mapped[Optional[datetime]] = mapped_column(DateTime)
    endDate: Mapped[Optional[datetime]] = mapped_column(DateTime)
    isCurrent: Mapped[bool] = mapped_column(Boolean, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String)
    gpa: Mapped[Optional[str]] = mapped_column(String)
    createdAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)

class WorkExperience(Base):
    __tablename__ = "work_experience"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    profileId: Mapped[str] = mapped_column(String, nullable=False)
    profile: Mapped[Optional["UserProfile"]] = relationship()
    company: Mapped[str] = mapped_column(String, nullable=False)
    position: Mapped[str] = mapped_column(String, nullable=False)
    location: Mapped[Optional[str]] = mapped_column(String)
    startDate: Mapped[Optional[datetime]] = mapped_column(DateTime)
    endDate: Mapped[Optional[datetime]] = mapped_column(DateTime)
    isCurrent: Mapped[bool] = mapped_column(Boolean, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String)
    achievements: Mapped[Optional[str]] = mapped_column(String)
    createdAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)

class Skill(Base):
    __tablename__ = "skill"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    profileId: Mapped[str] = mapped_column(String, nullable=False)
    profile: Mapped[Optional["UserProfile"]] = relationship()
    name: Mapped[str] = mapped_column(String, nullable=False)
    category: Mapped[str] = mapped_column(String, nullable=False)
    level: Mapped[Optional[str]] = mapped_column(String)
    createdAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)

class Certification(Base):
    __tablename__ = "certification"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    profileId: Mapped[str] = mapped_column(String, nullable=False)
    profile: Mapped[Optional["UserProfile"]] = relationship()
    name: Mapped[str] = mapped_column(String, nullable=False)
    issuer: Mapped[str] = mapped_column(String, nullable=False)
    issueDate: Mapped[Optional[datetime]] = mapped_column(DateTime)
    expirationDate: Mapped[Optional[datetime]] = mapped_column(DateTime)
    credentialId: Mapped[Optional[str]] = mapped_column(String)
    credentialUrl: Mapped[Optional[str]] = mapped_column(String)
    createdAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)

class ResumeTemplate(Base):
    __tablename__ = "resume_template"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(String, nullable=False)
    category: Mapped[str] = mapped_column(String, nullable=False)
    blocks: Mapped[str] = mapped_column(String, nullable=False)
    globalStyles: Mapped[str] = mapped_column(String, nullable=False)
    isPublic: Mapped[bool] = mapped_column(Boolean, nullable=False)
    isActive: Mapped[bool] = mapped_column(Boolean, nullable=False)
    previewImageUrl: Mapped[Optional[str]] = mapped_column(String)
    usageCount: Mapped[int] = mapped_column(Integer, nullable=False)
    createdAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    generatedResumes: Mapped[str] = mapped_column(String, nullable=False)

    __table_args__ = (Index("idx_resumetemplate_category", category),)
    __table_args__ = (Index("idx_resumetemplate_isPublic, isActive", isPublic, isActive),)

class GeneratedResume(Base):
    __tablename__ = "generated_resume"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    userId: Mapped[str] = mapped_column(String, nullable=False)
    user: Mapped[Optional["User"]] = relationship()
    templateId: Mapped[str] = mapped_column(String, nullable=False)
    template: Mapped[Optional["ResumeTemplate"]] = relationship()
    title: Mapped[str] = mapped_column(String, nullable=False)
    content: Mapped[str] = mapped_column(String, nullable=False)
    metadata: Mapped[Optional[str]] = mapped_column(String)
    isActive: Mapped[bool] = mapped_column(Boolean, nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    lastExportedAt: Mapped[Optional[datetime]] = mapped_column(DateTime)
    exportCount: Mapped[int] = mapped_column(Integer, nullable=False)
    createdAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    __table_args__ = (Index("idx_generatedresume_userId", userId),)
    __table_args__ = (Index("idx_generatedresume_templateId", templateId),)
