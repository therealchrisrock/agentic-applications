"""Profile aggregate root and related domain objects."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List
from uuid import UUID

from src.shared.domain.base_aggregate_root import BaseAggregateRoot
from src.shared.domain.value_object import ValueObject
from src.shared.domain.domain_event import DomainEvent
from src.shared.domain.exceptions import ValidationException, BusinessRuleException


@dataclass(frozen=True)
class PersonalInfo(ValueObject):
    """Personal information value object."""
    
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone_number: Optional[str] = None
    location: Optional[str] = None
    website: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    summary: Optional[str] = None
    
    def _validate(self) -> None:
        if self.full_name and len(self.full_name) > 255:
            raise ValidationException("Full name too long (max 255 characters)")
        if self.email and len(self.email) > 255:
            raise ValidationException("Email too long (max 255 characters)")
        if self.summary and len(self.summary) > 2000:
            raise ValidationException("Summary too long (max 2000 characters)")


@dataclass(frozen=True)
class Education(ValueObject):
    """Education value object."""
    
    institution: str
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    is_current: bool = False
    description: Optional[str] = None
    gpa: Optional[str] = None
    
    def _validate(self) -> None:
        if not self.institution or not self.institution.strip():
            raise ValidationException("Institution is required")
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValidationException("Start date cannot be after end date")
        if self.description and len(self.description) > 1000:
            raise ValidationException("Description too long (max 1000 characters)")


@dataclass(frozen=True)
class WorkExperience(ValueObject):
    """Work experience value object."""
    
    company: str
    position: str
    location: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    is_current: bool = False
    description: Optional[str] = None
    achievements: Optional[str] = None
    
    def _validate(self) -> None:
        if not self.company or not self.company.strip():
            raise ValidationException("Company is required")
        if not self.position or not self.position.strip():
            raise ValidationException("Position is required")
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValidationException("Start date cannot be after end date")
        if self.description and len(self.description) > 1000:
            raise ValidationException("Description too long (max 1000 characters)")


@dataclass(frozen=True)
class Skill(ValueObject):
    """Skill value object."""
    
    name: str
    category: str  # technical, soft, language
    level: Optional[str] = None  # beginner, intermediate, advanced, expert
    
    def _validate(self) -> None:
        if not self.name or not self.name.strip():
            raise ValidationException("Skill name is required")
        if not self.category or not self.category.strip():
            raise ValidationException("Skill category is required")
        if self.category not in ["technical", "soft", "language"]:
            raise ValidationException("Invalid skill category")
        if self.level and self.level not in ["beginner", "intermediate", "advanced", "expert"]:
            raise ValidationException("Invalid skill level")


@dataclass(frozen=True)
class Certification(ValueObject):
    """Certification value object."""
    
    name: str
    issuer: str
    issue_date: Optional[datetime] = None
    expiration_date: Optional[datetime] = None
    credential_id: Optional[str] = None
    credential_url: Optional[str] = None
    
    def _validate(self) -> None:
        if not self.name or not self.name.strip():
            raise ValidationException("Certification name is required")
        if not self.issuer or not self.issuer.strip():
            raise ValidationException("Issuer is required")
        if self.issue_date and self.expiration_date and self.issue_date > self.expiration_date:
            raise ValidationException("Issue date cannot be after expiration date")


# Domain Events
@dataclass(frozen=True)
class ProfileCreatedEvent:
    """Event raised when a profile is created."""
    
    user_id: str
    completion_percentage: int
    event_type: str = "ProfileCreated"
    
    def get_event_data(self) -> dict:
        return {
            "user_id": self.user_id,
            "completion_percentage": self.completion_percentage
        }


@dataclass(frozen=True)
class ProfileUpdatedEvent:
    """Event raised when profile is updated."""
    
    old_completion_percentage: int
    new_completion_percentage: int
    event_type: str = "ProfileUpdated"
    
    def get_event_data(self) -> dict:
        return {
            "old_completion_percentage": self.old_completion_percentage,
            "new_completion_percentage": self.new_completion_percentage
        }


@dataclass(frozen=True)
class ProfileCompletedEvent:
    """Event raised when profile is completed (80%+ completion)."""
    
    completion_percentage: int
    event_type: str = "ProfileCompleted"
    
    def get_event_data(self) -> dict:
        return {
            "completion_percentage": self.completion_percentage
        }


class UserProfile(BaseAggregateRoot):
    """User Profile aggregate root.
    
    Manages all profile-related information including personal info,
    education, work experience, skills, and certifications.
    """
    
    def __init__(
        self,
        profile_id: Optional[UUID] = None,
        user_id: Optional[str] = None,
        personal_info: Optional[PersonalInfo] = None,
        education: Optional[List[Education]] = None,
        work_experience: Optional[List[WorkExperience]] = None,
        skills: Optional[List[Skill]] = None,
        certifications: Optional[List[Certification]] = None,
        completion_percentage: int = 0,
        is_completed: bool = False,
        # Original resume metadata
        original_resume_url: Optional[str] = None,
        original_resume_filename: Optional[str] = None,
        original_resume_size: Optional[int] = None,
        original_resume_type: Optional[str] = None,
        resume_uploaded_at: Optional[datetime] = None,
        created_at: Optional[datetime] = None,
        version: int = 0
    ) -> None:
        super().__init__(profile_id, version)
        self._user_id = user_id
        self._personal_info = personal_info or PersonalInfo()
        self._education = education or []
        self._work_experience = work_experience or []
        self._skills = skills or []
        self._certifications = certifications or []
        self._completion_percentage = completion_percentage
        self._is_completed = is_completed
        # Original resume metadata
        self._original_resume_url = original_resume_url
        self._original_resume_filename = original_resume_filename
        self._original_resume_size = original_resume_size
        self._original_resume_type = original_resume_type
        self._resume_uploaded_at = resume_uploaded_at
        self._created_at = created_at or datetime.utcnow()
    
    @classmethod
    def create(cls, user_id: str, personal_info: PersonalInfo) -> "UserProfile":
        """Factory method to create a new profile.
        
        Args:
            user_id: ID of the user this profile belongs to
            personal_info: Initial personal information
            
        Returns:
            New UserProfile aggregate
        """
        profile = cls(
            user_id=user_id,
            personal_info=personal_info,
            created_at=datetime.utcnow()
        )
        
        # Calculate initial completion percentage
        profile._recalculate_completion()
        
        # Raise domain event
        profile.add_domain_event(
            ProfileCreatedEvent(
                aggregate_id=profile.id,
                user_id=user_id,
                completion_percentage=profile._completion_percentage
            )
        )
        
        return profile
    
    @classmethod
    def from_persistence(
        cls,
        id: str,
        user_id: str,
        personal_info: "PersonalInfo",
        education: List["Education"],
        work_experience: List["WorkExperience"],
        skills: List["Skill"],
        certifications: List["Certification"],
        completion_percentage: int,
        is_completed: bool,
        created_at: datetime,
        updated_at: datetime,
        original_resume_url: Optional[str] = None,
        original_resume_filename: Optional[str] = None,
        original_resume_size: Optional[int] = None,
        original_resume_type: Optional[str] = None,
        resume_uploaded_at: Optional[datetime] = None,
        version: int = 0
    ) -> "UserProfile":
        """Recreate profile from persistence layer."""
        from uuid import UUID
        profile = cls(
            profile_id=UUID(id) if isinstance(id, str) else id,
            user_id=user_id,
            personal_info=personal_info,
            education=education,
            work_experience=work_experience,
            skills=skills,
            certifications=certifications,
            completion_percentage=completion_percentage,
            is_completed=is_completed,
            original_resume_url=original_resume_url,
            original_resume_filename=original_resume_filename,
            original_resume_size=original_resume_size,
            original_resume_type=original_resume_type,
            resume_uploaded_at=resume_uploaded_at,
            created_at=created_at,
            version=version
        )
        
        # Set updated_at (this would need to be added to the aggregate)
        profile._updated_at = updated_at
        
        # Don't emit domain events when loading from persistence
        profile.clear_domain_events()
        
        return profile
    
    @property
    def user_id(self) -> str:
        """Get the user ID this profile belongs to."""
        return self._user_id
    
    @property
    def personal_info(self) -> PersonalInfo:
        """Get personal information."""
        return self._personal_info
    
    @property
    def education(self) -> List[Education]:
        """Get education list."""
        return self._education.copy()
    
    @property
    def work_experience(self) -> List[WorkExperience]:
        """Get work experience list."""
        return self._work_experience.copy()
    
    @property
    def skills(self) -> List[Skill]:
        """Get skills list."""
        return self._skills.copy()
    
    @property
    def certifications(self) -> List[Certification]:
        """Get certifications list."""
        return self._certifications.copy()
    
    @property
    def completion_percentage(self) -> int:
        """Get completion percentage."""
        return self._completion_percentage
    
    @property
    def is_completed(self) -> bool:
        """Check if profile is completed (80%+ completion)."""
        return self._is_completed
    
    @property
    def original_resume_url(self) -> Optional[str]:
        """Get original resume URL."""
        return self._original_resume_url
    
    @property
    def original_resume_filename(self) -> Optional[str]:
        """Get original resume filename."""
        return self._original_resume_filename
    
    @property
    def original_resume_size(self) -> Optional[int]:
        """Get original resume size."""
        return self._original_resume_size
    
    @property
    def original_resume_type(self) -> Optional[str]:
        """Get original resume type."""
        return self._original_resume_type
    
    @property
    def resume_uploaded_at(self) -> Optional[datetime]:
        """Get resume upload timestamp."""
        return self._resume_uploaded_at
    
    def update_personal_info(self, personal_info: PersonalInfo) -> None:
        """Update personal information.
        
        Args:
            personal_info: New personal information
        """
        old_completion = self._completion_percentage
        self._personal_info = personal_info
        self._recalculate_completion()
        self.update_timestamp()
        
        self._raise_update_event(old_completion)
    
    def update_resume_metadata(
        self,
        resume_url: str,
        filename: str,
        size: int,
        file_type: str,
        uploaded_at: Optional[datetime] = None
    ) -> None:
        """Update original resume metadata.
        
        Args:
            resume_url: URL to the stored resume file
            filename: Original filename
            size: File size in bytes
            file_type: MIME type of the file
            uploaded_at: When the resume was uploaded
        """
        self._original_resume_url = resume_url
        self._original_resume_filename = filename
        self._original_resume_size = size
        self._original_resume_type = file_type
        self._resume_uploaded_at = uploaded_at or datetime.utcnow()
        self.update_timestamp()
    
    def add_education(self, education: Education) -> None:
        """Add education entry.
        
        Args:
            education: Education to add
        """
        old_completion = self._completion_percentage
        self._education.append(education)
        self._recalculate_completion()
        self.update_timestamp()
        
        self._raise_update_event(old_completion)
    
    def update_education(self, index: int, education: Education) -> None:
        """Update education entry.
        
        Args:
            index: Index of education to update
            education: Updated education
            
        Raises:
            BusinessRuleException: If index is invalid
        """
        if index < 0 or index >= len(self._education):
            raise BusinessRuleException("Invalid education index")
        
        old_completion = self._completion_percentage
        self._education[index] = education
        self._recalculate_completion()
        self.update_timestamp()
        
        self._raise_update_event(old_completion)
    
    def remove_education(self, index: int) -> None:
        """Remove education entry.
        
        Args:
            index: Index of education to remove
            
        Raises:
            BusinessRuleException: If index is invalid
        """
        if index < 0 or index >= len(self._education):
            raise BusinessRuleException("Invalid education index")
        
        old_completion = self._completion_percentage
        self._education.pop(index)
        self._recalculate_completion()
        self.update_timestamp()
        
        self._raise_update_event(old_completion)
    
    def add_work_experience(self, work_experience: WorkExperience) -> None:
        """Add work experience entry.
        
        Args:
            work_experience: Work experience to add
        """
        old_completion = self._completion_percentage
        self._work_experience.append(work_experience)
        self._recalculate_completion()
        self.update_timestamp()
        
        self._raise_update_event(old_completion)
    
    def update_work_experience(self, index: int, work_experience: WorkExperience) -> None:
        """Update work experience entry.
        
        Args:
            index: Index of work experience to update
            work_experience: Updated work experience
            
        Raises:
            BusinessRuleException: If index is invalid
        """
        if index < 0 or index >= len(self._work_experience):
            raise BusinessRuleException("Invalid work experience index")
        
        old_completion = self._completion_percentage
        self._work_experience[index] = work_experience
        self._recalculate_completion()
        self.update_timestamp()
        
        self._raise_update_event(old_completion)
    
    def remove_work_experience(self, index: int) -> None:
        """Remove work experience entry.
        
        Args:
            index: Index of work experience to remove
            
        Raises:
            BusinessRuleException: If index is invalid
        """
        if index < 0 or index >= len(self._work_experience):
            raise BusinessRuleException("Invalid work experience index")
        
        old_completion = self._completion_percentage
        self._work_experience.pop(index)
        self._recalculate_completion()
        self.update_timestamp()
        
        self._raise_update_event(old_completion)
    
    def add_skill(self, skill: Skill) -> None:
        """Add skill.
        
        Args:
            skill: Skill to add
        """
        # Check if skill already exists
        if any(s.name.lower() == skill.name.lower() and s.category == skill.category for s in self._skills):
            raise BusinessRuleException("Skill already exists")
        
        old_completion = self._completion_percentage
        self._skills.append(skill)
        self._recalculate_completion()
        self.update_timestamp()
        
        self._raise_update_event(old_completion)
    
    def update_skill(self, index: int, skill: Skill) -> None:
        """Update skill.
        
        Args:
            index: Index of skill to update
            skill: Updated skill
            
        Raises:
            BusinessRuleException: If index is invalid or skill already exists
        """
        if index < 0 or index >= len(self._skills):
            raise BusinessRuleException("Invalid skill index")
        
        # Check if skill already exists (excluding current index)
        if any(i != index and s.name.lower() == skill.name.lower() and s.category == skill.category 
               for i, s in enumerate(self._skills)):
            raise BusinessRuleException("Skill already exists")
        
        old_completion = self._completion_percentage
        self._skills[index] = skill
        self._recalculate_completion()
        self.update_timestamp()
        
        self._raise_update_event(old_completion)
    
    def remove_skill(self, index: int) -> None:
        """Remove skill.
        
        Args:
            index: Index of skill to remove
            
        Raises:
            BusinessRuleException: If index is invalid
        """
        if index < 0 or index >= len(self._skills):
            raise BusinessRuleException("Invalid skill index")
        
        old_completion = self._completion_percentage
        self._skills.pop(index)
        self._recalculate_completion()
        self.update_timestamp()
        
        self._raise_update_event(old_completion)
    
    def add_certification(self, certification: Certification) -> None:
        """Add certification.
        
        Args:
            certification: Certification to add
        """
        old_completion = self._completion_percentage
        self._certifications.append(certification)
        self._recalculate_completion()
        self.update_timestamp()
        
        self._raise_update_event(old_completion)
    
    def update_certification(self, index: int, certification: Certification) -> None:
        """Update certification.
        
        Args:
            index: Index of certification to update
            certification: Updated certification
            
        Raises:
            BusinessRuleException: If index is invalid
        """
        if index < 0 or index >= len(self._certifications):
            raise BusinessRuleException("Invalid certification index")
        
        old_completion = self._completion_percentage
        self._certifications[index] = certification
        self._recalculate_completion()
        self.update_timestamp()
        
        self._raise_update_event(old_completion)
    
    def remove_certification(self, index: int) -> None:
        """Remove certification.
        
        Args:
            index: Index of certification to remove
            
        Raises:
            BusinessRuleException: If index is invalid
        """
        if index < 0 or index >= len(self._certifications):
            raise BusinessRuleException("Invalid certification index")
        
        old_completion = self._completion_percentage
        self._certifications.pop(index)
        self._recalculate_completion()
        self.update_timestamp()
        
        self._raise_update_event(old_completion)
    
    def _recalculate_completion(self) -> None:
        """Recalculate completion percentage based on filled fields."""
        total_fields = 0
        filled_fields = 0
        
        # Personal info fields (weight: 40%)
        personal_fields = [
            self._personal_info.full_name,
            self._personal_info.email,
            self._personal_info.phone_number,
            self._personal_info.location,
            self._personal_info.website,
            self._personal_info.linkedin,
            self._personal_info.github,
            self._personal_info.summary
        ]
        
        for field in personal_fields:
            total_fields += 5  # Weight personal fields more heavily
            if field and str(field).strip():
                filled_fields += 5
        
        # Education (weight: 20%)
        total_fields += 20
        if self._education:
            filled_fields += 20
        
        # Work experience (weight: 20%)
        total_fields += 20
        if self._work_experience:
            filled_fields += 20
        
        # Skills (weight: 15%)
        total_fields += 15
        if self._skills:
            filled_fields += 15
        
        # Certifications (weight: 5%)
        total_fields += 5
        if self._certifications:
            filled_fields += 5
        
        self._completion_percentage = round((filled_fields / total_fields) * 100) if total_fields > 0 else 0
        self._is_completed = self._completion_percentage >= 80
    
    def _raise_update_event(self, old_completion: int) -> None:
        """Raise appropriate update events.
        
        Args:
            old_completion: Previous completion percentage
        """
        # Always raise update event
        self.add_domain_event(
            ProfileUpdatedEvent(
                aggregate_id=self.id,
                old_completion_percentage=old_completion,
                new_completion_percentage=self._completion_percentage
            )
        )
        
        # Raise completion event if profile became complete
        if not (old_completion >= 80) and self._completion_percentage >= 80:
            self.add_domain_event(
                ProfileCompletedEvent(
                    aggregate_id=self.id,
                    completion_percentage=self._completion_percentage
                )
            )