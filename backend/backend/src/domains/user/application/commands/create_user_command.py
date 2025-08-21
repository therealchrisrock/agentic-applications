"""Create user command and handler."""

from typing import Optional
from uuid import UUID

from pydantic import Field, field_validator

from .....shared.application.base_command import BaseCommand
from .....shared.application.base_handler import BaseCommandHandler, CommandResult
from .....shared.infrastructure.sqlalchemy_uow import SQLAlchemyUnitOfWork
from .....shared.domain.exceptions import ValidationException, BusinessRuleException
from ...domain.user_aggregate import User
from ...domain.user_repository import IUserRepository
from ...infrastructure.repositories.user_repository import SQLAlchemyUserRepository

import hashlib


class CreateUserCommand(BaseCommand):
    """Command to create a new user."""
    
    email: str = Field(..., description="User's email address")
    first_name: str = Field(..., description="User's first name")
    last_name: str = Field(..., description="User's last name")
    password: str = Field(..., min_length=8, description="User's password")
    phone: Optional[str] = Field(None, description="User's phone number")
    location: Optional[str] = Field(None, description="User's location")
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        """Validate email format."""
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, v):
            raise ValueError(f"Invalid email format: {v}")
        return v.lower()
    
    @field_validator('first_name', 'last_name')
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Validate name fields."""
        if not v or not v.strip():
            raise ValueError("Name cannot be empty")
        if len(v) > 100:
            raise ValueError("Name too long (max 100 characters)")
        return v.strip()


class CreateUserCommandHandler(BaseCommandHandler[CreateUserCommand]):
    """Handler for creating new users.
    
    Orchestrates user creation, ensuring business rules are followed
    and domain events are properly dispatched.
    """
    
    def __init__(
        self,
        unit_of_work: SQLAlchemyUnitOfWork,
        user_repository: IUserRepository
    ) -> None:
        self._uow = unit_of_work
        self._user_repository = user_repository
    
    async def handle(self, command: CreateUserCommand) -> CommandResult:
        """Handle user creation command.
        
        Args:
            command: Create user command
            
        Returns:
            CommandResult with new user ID
            
        Raises:
            BusinessRuleException: If email already exists
            ValidationException: If validation fails
        """
        async with self._uow:
            # Check if email already exists
            if await self._user_repository.email_exists(command.email):
                raise BusinessRuleException(
                    f"User with email {command.email} already exists"
                )
            
            # Hash the password (simplified - use proper hashing in production)
            hashed_password = self._hash_password(command.password)
            
            # Create the user aggregate
            user = User.create(
                email=command.email,
                first_name=command.first_name,
                last_name=command.last_name,
                hashed_password=hashed_password,
                phone=command.phone,
                location=command.location
            )
            
            # Add to repository
            await self._user_repository.add(user)
            
            # Unit of work will commit and dispatch events
            
            return CommandResult(
                success=True,
                aggregate_id=user.id,
                message=f"User created successfully with email {command.email}",
                version=user.version
            )
    
    def _hash_password(self, password: str) -> str:
        """Hash a password (simplified - use bcrypt in production).
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password
        """
        return hashlib.sha256(password.encode()).hexdigest()