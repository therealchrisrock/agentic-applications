"""SQLAlchemy models generated from Prisma schema."""
from datetime import datetime
from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text, ForeignKey, Index, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from typing import Optional, List
from uuid import UUID


class Base(DeclarativeBase):
    pass


class Account(Base):
    __tablename__ = "account"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    userId: Mapped[str] = mapped_column(String, ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    type: Mapped[str] = mapped_column(String, nullable=False)
    provider: Mapped[str] = mapped_column(String, nullable=False)
    providerAccountId: Mapped[str] = mapped_column(String, nullable=False)
    refresh_token: Mapped[Optional[str]] = mapped_column(Text)
    access_token: Mapped[Optional[str]] = mapped_column(Text)
    expires_at: Mapped[Optional[int]] = mapped_column(Integer)
    token_type: Mapped[Optional[str]] = mapped_column(String)
    scope: Mapped[Optional[str]] = mapped_column(String)
    id_token: Mapped[Optional[str]] = mapped_column(Text)
    session_state: Mapped[Optional[str]] = mapped_column(String)
    refresh_token_expires_in: Mapped[Optional[int]] = mapped_column(Integer)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="accounts")

    __table_args__ = (UniqueConstraint("provider", "providerAccountId"),)


class Session(Base):
    __tablename__ = "session"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    sessionToken: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    userId: Mapped[str] = mapped_column(String, ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    expires: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="sessions")


class User(Base):
    __tablename__ = "user"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[Optional[str]] = mapped_column(String)
    email: Mapped[Optional[str]] = mapped_column(String, unique=True)
    emailVerified: Mapped[Optional[datetime]] = mapped_column(DateTime)
    image: Mapped[Optional[str]] = mapped_column(String)
    password: Mapped[Optional[str]] = mapped_column(String)

    # Relationships
    accounts: Mapped[List["Account"]] = relationship("Account", back_populates="user")
    sessions: Mapped[List["Session"]] = relationship("Session", back_populates="user")
    profile: Mapped[Optional["UserProfile"]] = relationship("UserProfile", back_populates="user", uselist=False)
    generatedResumes: Mapped[List["GeneratedResume"]] = relationship("GeneratedResume", back_populates="user")


class VerificationToken(Base):
    __tablename__ = "verification_token"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(__import__('uuid').uuid4()))
    identifier: Mapped[str] = mapped_column(String, nullable=False)
    token: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    expires: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    __table_args__ = (UniqueConstraint("identifier", "token"),)


class UserProfile(Base):
    __tablename__ = "user_profile"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    userId: Mapped[str] = mapped_column(String, ForeignKey("user.id", ondelete="CASCADE"), unique=True, nullable=False)
    
    # Personal Information
    fullName: Mapped[Optional[str]] = mapped_column(String)
    email: Mapped[Optional[str]] = mapped_column(String)
    phoneNumber: Mapped[Optional[str]] = mapped_column(String)
    location: Mapped[Optional[str]] = mapped_column(String)
    website: Mapped[Optional[str]] = mapped_column(String)
    linkedin: Mapped[Optional[str]] = mapped_column(String)
    github: Mapped[Optional[str]] = mapped_column(String)
    summary: Mapped[Optional[str]] = mapped_column(Text)
    
    # Profile completion tracking
    completionPercentage: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    isCompleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    
    # Timestamps
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="profile")
    education: Mapped[List["Education"]] = relationship("Education", back_populates="profile", cascade="all, delete-orphan")
    workExperience: Mapped[List["WorkExperience"]] = relationship("WorkExperience", back_populates="profile", cascade="all, delete-orphan")
    skills: Mapped[List["Skill"]] = relationship("Skill", back_populates="profile", cascade="all, delete-orphan")
    certifications: Mapped[List["Certification"]] = relationship("Certification", back_populates="profile", cascade="all, delete-orphan")


class Education(Base):
    __tablename__ = "education"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    profileId: Mapped[str] = mapped_column(String, ForeignKey("user_profile.id", ondelete="CASCADE"), nullable=False)
    
    institution: Mapped[str] = mapped_column(String, nullable=False)
    degree: Mapped[Optional[str]] = mapped_column(String)
    fieldOfStudy: Mapped[Optional[str]] = mapped_column(String)
    startDate: Mapped[Optional[datetime]] = mapped_column(DateTime)
    endDate: Mapped[Optional[datetime]] = mapped_column(DateTime)
    isCurrent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    gpa: Mapped[Optional[str]] = mapped_column(String)
    
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    profile: Mapped["UserProfile"] = relationship("UserProfile", back_populates="education")


class WorkExperience(Base):
    __tablename__ = "work_experience"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    profileId: Mapped[str] = mapped_column(String, ForeignKey("user_profile.id", ondelete="CASCADE"), nullable=False)
    
    company: Mapped[str] = mapped_column(String, nullable=False)
    position: Mapped[str] = mapped_column(String, nullable=False)
    location: Mapped[Optional[str]] = mapped_column(String)
    startDate: Mapped[Optional[datetime]] = mapped_column(DateTime)
    endDate: Mapped[Optional[datetime]] = mapped_column(DateTime)
    isCurrent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    achievements: Mapped[Optional[str]] = mapped_column(Text)  # JSON array of achievements
    
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    profile: Mapped["UserProfile"] = relationship("UserProfile", back_populates="workExperience")


class Skill(Base):
    __tablename__ = "skill"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    profileId: Mapped[str] = mapped_column(String, ForeignKey("user_profile.id", ondelete="CASCADE"), nullable=False)
    
    name: Mapped[str] = mapped_column(String, nullable=False)
    category: Mapped[str] = mapped_column(String, nullable=False)  # e.g., "technical", "soft", "language"
    level: Mapped[Optional[str]] = mapped_column(String)  # e.g., "beginner", "intermediate", "advanced", "expert"
    
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    profile: Mapped["UserProfile"] = relationship("UserProfile", back_populates="skills")


class Certification(Base):
    __tablename__ = "certification"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    profileId: Mapped[str] = mapped_column(String, ForeignKey("user_profile.id", ondelete="CASCADE"), nullable=False)
    
    name: Mapped[str] = mapped_column(String, nullable=False)
    issuer: Mapped[str] = mapped_column(String, nullable=False)
    issueDate: Mapped[Optional[datetime]] = mapped_column(DateTime)
    expirationDate: Mapped[Optional[datetime]] = mapped_column(DateTime)
    credentialId: Mapped[Optional[str]] = mapped_column(String)
    credentialUrl: Mapped[Optional[str]] = mapped_column(String)
    
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    profile: Mapped["UserProfile"] = relationship("UserProfile", back_populates="certifications")


class ResumeTemplate(Base):
    __tablename__ = "resume_template"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(String, nullable=False)
    category: Mapped[str] = mapped_column(String, nullable=False)  # 'tech', 'creative', 'business', 'academic'
    
    # Template structure and styling
    blocks: Mapped[str] = mapped_column(Text, nullable=False)  # JSON array of Block objects
    globalStyles: Mapped[str] = mapped_column(Text, nullable=False)  # JSON object with global styling options
    
    # Template metadata
    isPublic: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    isActive: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    previewImageUrl: Mapped[Optional[str]] = mapped_column(String)
    
    # Usage tracking
    usageCount: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Timestamps
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    generatedResumes: Mapped[List["GeneratedResume"]] = relationship("GeneratedResume", back_populates="template")
    
    __table_args__ = (
        Index("idx_category", "category"),
        Index("idx_public_active", "isPublic", "isActive"),
    )


class GeneratedResume(Base):
    __tablename__ = "generated_resume"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    userId: Mapped[str] = mapped_column(String, ForeignKey("user.id", ondelete="CASCADE"), nullable=False)
    templateId: Mapped[str] = mapped_column(String, ForeignKey("resume_template.id"), nullable=False)
    
    # Resume content and metadata
    title: Mapped[str] = mapped_column(String, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)  # JSON object with filled template blocks
    resume_metadata: Mapped[Optional[str]] = mapped_column("resume_metadata", Text)  # JSON object with generation metadata
    
    # Status and versioning
    isActive: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    
    # Export tracking
    lastExportedAt: Mapped[Optional[datetime]] = mapped_column(DateTime)
    exportCount: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Timestamps
    createdAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updatedAt: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="generatedResumes")
    template: Mapped["ResumeTemplate"] = relationship("ResumeTemplate", back_populates="generatedResumes")
    
    __table_args__ = (
        Index("idx_user_id", "userId"),
        Index("idx_template_id", "templateId"),
    )