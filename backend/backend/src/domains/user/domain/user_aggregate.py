"""User aggregate root and related domain objects."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List
from uuid import UUID
import re

from ....shared.domain.base_aggregate_root import BaseAggregateRoot
from ....shared.domain.value_object import ValueObject
from ....shared.domain.domain_event import DomainEvent
from ....shared.domain.exceptions import ValidationException, BusinessRuleException


@dataclass(frozen=True)
class Email(ValueObject):
    """Email value object with validation."""
    
    value: str
    
    def _validate(self) -> None:
        if not self.value:
            raise ValidationException("Email cannot be empty")
        
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, self.value):
            raise ValidationException(f"Invalid email format: {self.value}")


@dataclass(frozen=True)
class UserProfile(ValueObject):
    """User profile value object."""
    
    first_name: str
    last_name: str
    phone: Optional[str] = None
    location: Optional[str] = None
    bio: Optional[str] = None
    
    def _validate(self) -> None:
        if not self.first_name or not self.first_name.strip():
            raise ValidationException("First name cannot be empty")
        if not self.last_name or not self.last_name.strip():
            raise ValidationException("Last name cannot be empty")
        if len(self.first_name) > 100:
            raise ValidationException("First name too long (max 100 characters)")
        if len(self.last_name) > 100:
            raise ValidationException("Last name too long (max 100 characters)")
        if self.bio and len(self.bio) > 1000:
            raise ValidationException("Bio too long (max 1000 characters)")
    
    @property
    def full_name(self) -> str:
        """Get the user's full name."""
        return f"{self.first_name} {self.last_name}"


@dataclass(frozen=True)
class UserCreatedEvent(DomainEvent):
    """Event raised when a new user is created."""
    
    event_type: str = "UserCreated"
    email: str
    first_name: str
    last_name: str
    
    def get_event_data(self) -> dict:
        return {
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name
        }


@dataclass(frozen=True)
class UserProfileUpdatedEvent(DomainEvent):
    """Event raised when user profile is updated."""
    
    event_type: str = "UserProfileUpdated"
    old_profile: UserProfile
    new_profile: UserProfile
    
    def get_event_data(self) -> dict:
        return {
            "old_first_name": self.old_profile.first_name,
            "old_last_name": self.old_profile.last_name,
            "new_first_name": self.new_profile.first_name,
            "new_last_name": self.new_profile.last_name
        }


@dataclass(frozen=True)
class UserEmailChangedEvent(DomainEvent):
    """Event raised when user email is changed."""
    
    event_type: str = "UserEmailChanged"
    old_email: str
    new_email: str
    
    def get_event_data(self) -> dict:
        return {
            "old_email": self.old_email,
            "new_email": self.new_email
        }


@dataclass(frozen=True)
class UserDeactivatedEvent(DomainEvent):
    """Event raised when user is deactivated."""
    
    event_type: str = "UserDeactivated"
    reason: str
    
    def get_event_data(self) -> dict:
        return {"reason": self.reason}


class User(BaseAggregateRoot):
    """User aggregate root.
    
    The User aggregate maintains user identity and profile information,
    enforcing business rules around user management.
    """
    
    def __init__(
        self,
        user_id: Optional[UUID] = None,
        email: Optional[Email] = None,
        profile: Optional[UserProfile] = None,
        hashed_password: Optional[str] = None,
        is_active: bool = True,
        is_verified: bool = False,
        created_at: Optional[datetime] = None,
        version: int = 0
    ) -> None:
        super().__init__(user_id, version)
        self._email = email
        self._profile = profile
        self._hashed_password = hashed_password
        self._is_active = is_active
        self._is_verified = is_verified
        self._created_at = created_at or datetime.utcnow()
        self._last_login: Optional[datetime] = None
        self._failed_login_attempts = 0
        self._locked_until: Optional[datetime] = None
    
    @classmethod
    def create(
        cls,
        email: str,
        first_name: str,
        last_name: str,
        hashed_password: str,
        phone: Optional[str] = None,
        location: Optional[str] = None
    ) -> "User":
        """Factory method to create a new user.
        
        Args:
            email: User's email address
            first_name: User's first name
            last_name: User's last name
            hashed_password: Pre-hashed password
            phone: Optional phone number
            location: Optional location
            
        Returns:
            New User aggregate
            
        Raises:
            ValidationException: If validation fails
        """
        email_vo = Email(value=email)
        profile = UserProfile(
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            location=location
        )
        
        user = cls(
            email=email_vo,
            profile=profile,
            hashed_password=hashed_password,
            is_active=True,
            is_verified=False
        )
        
        # Raise domain event
        user.add_domain_event(
            UserCreatedEvent(
                aggregate_id=user.id,
                email=email,
                first_name=first_name,
                last_name=last_name
            )
        )
        
        return user
    
    @property
    def email(self) -> str:
        """Get user's email address."""
        return self._email.value if self._email else ""
    
    @property
    def profile(self) -> UserProfile:
        """Get user's profile."""
        return self._profile
    
    @property
    def is_active(self) -> bool:
        """Check if user is active."""
        return self._is_active
    
    @property
    def is_verified(self) -> bool:
        """Check if user's email is verified."""
        return self._is_verified
    
    @property
    def is_locked(self) -> bool:
        """Check if user account is temporarily locked."""
        if not self._locked_until:
            return False
        return datetime.utcnow() < self._locked_until
    
    def update_profile(
        self,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        phone: Optional[str] = None,
        location: Optional[str] = None,
        bio: Optional[str] = None
    ) -> None:
        \"\"\"Update user profile information.
        
        Args:
            first_name: New first name
            last_name: New last name
            phone: New phone number
            location: New location
            bio: New bio
            
        Raises:
            BusinessRuleException: If user is not active
            ValidationException: If validation fails
        \"\"\"
        if not self._is_active:
            raise BusinessRuleException("Cannot update profile of inactive user")
        
        old_profile = self._profile
        
        # Use existing values if not provided
        new_profile = UserProfile(
            first_name=first_name or old_profile.first_name,
            last_name=last_name or old_profile.last_name,
            phone=phone if phone is not None else old_profile.phone,
            location=location if location is not None else old_profile.location,
            bio=bio if bio is not None else old_profile.bio
        )
        
        self._profile = new_profile
        self.update_timestamp()
        
        # Raise domain event
        self.add_domain_event(
            UserProfileUpdatedEvent(
                aggregate_id=self.id,
                old_profile=old_profile,
                new_profile=new_profile
            )
        )
    
    def change_email(self, new_email: str) -> None:
        \"\"\"Change user's email address.
        
        Args:
            new_email: New email address
            
        Raises:
            BusinessRuleException: If user is not active
            ValidationException: If email is invalid
        \"\"\"
        if not self._is_active:
            raise BusinessRuleException("Cannot change email of inactive user")
        
        old_email = self.email
        new_email_vo = Email(value=new_email)
        
        if old_email == new_email:
            return  # No change needed
        
        self._email = new_email_vo
        self._is_verified = False  # Require re-verification
        self.update_timestamp()
        
        # Raise domain event
        self.add_domain_event(
            UserEmailChangedEvent(
                aggregate_id=self.id,
                old_email=old_email,
                new_email=new_email
            )
        )
    
    def verify_email(self) -> None:
        \"\"\"Mark user's email as verified.
        
        Raises:
            BusinessRuleException: If already verified
        \"\"\"
        if self._is_verified:
            raise BusinessRuleException("Email is already verified")
        
        self._is_verified = True
        self.update_timestamp()
    
    def deactivate(self, reason: str) -> None:
        \"\"\"Deactivate user account.
        
        Args:
            reason: Reason for deactivation
            
        Raises:
            BusinessRuleException: If already inactive
        \"\"\"
        if not self._is_active:
            raise BusinessRuleException("User is already inactive")
        
        self._is_active = False
        self.update_timestamp()
        
        # Raise domain event
        self.add_domain_event(
            UserDeactivatedEvent(
                aggregate_id=self.id,
                reason=reason
            )
        )
    
    def reactivate(self) -> None:
        \"\"\"Reactivate user account.
        
        Raises:
            BusinessRuleException: If already active
        \"\"\"
        if self._is_active:
            raise BusinessRuleException("User is already active")
        
        self._is_active = True
        self._failed_login_attempts = 0
        self._locked_until = None
        self.update_timestamp()
    
    def record_successful_login(self) -> None:
        \"\"\"Record a successful login attempt.\"\"\"
        self._last_login = datetime.utcnow()
        self._failed_login_attempts = 0
        self._locked_until = None
    
    def record_failed_login(self) -> None:
        \"\"\"Record a failed login attempt.
        
        Locks account after 5 failed attempts.
        \"\"\"
        self._failed_login_attempts += 1
        
        if self._failed_login_attempts >= 5:
            # Lock account for 30 minutes
            self._locked_until = datetime.utcnow() + timedelta(minutes=30)
            
    def is_password_valid(self, hashed_password: str) -> bool:
        \"\"\"Check if provided password hash matches stored hash.
        
        Args:
            hashed_password: Password hash to check
            
        Returns:
            True if password is valid
        \"\"\"
        return self._hashed_password == hashed_password
    
    def update_password(self, new_hashed_password: str) -> None:
        \"\"\"Update user's password.
        
        Args:
            new_hashed_password: New password hash
            
        Raises:
            BusinessRuleException: If user is not active
        \"\"\"
        if not self._is_active:
            raise BusinessRuleException("Cannot update password of inactive user")
        
        self._hashed_password = new_hashed_password
        self.update_timestamp()

from datetime import timedelta  # Add this import at the top