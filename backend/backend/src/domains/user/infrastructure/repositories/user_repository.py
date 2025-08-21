"""SQLAlchemy implementation of User repository."""

from typing import Optional, List, Dict
from uuid import UUID

from sqlalchemy import select, exists, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from ....domain.user_repository import IUserRepository
from ....domain.user_aggregate import User, Email, UserProfile
from ..models.user_model import UserModel
from .....shared.domain.specification import Specification
from .....shared.domain.exceptions import (
    EntityNotFoundException,
    ConcurrencyException
)


class SQLAlchemyUserRepository(IUserRepository):
    """SQLAlchemy implementation of User repository.
    
    Handles persistence and retrieval of User aggregates using SQLAlchemy.
    """
    
    def __init__(self, session: Optional[AsyncSession] = None) -> None:
        self._session = session
        self._tracked_aggregates: Dict[UUID, User] = {}
    
    def set_session(self, session: AsyncSession) -> None:
        """Set the database session.
        
        Args:
            session: SQLAlchemy async session
        """
        self._session = session
    
    @property
    def session(self) -> AsyncSession:
        """Get the current database session.
        
        Raises:
            RuntimeError: If no session is set
        """
        if not self._session:
            raise RuntimeError("No database session set")
        return self._session
    
    def get_tracked_aggregates(self) -> List[User]:
        """Get all tracked aggregates for event collection."""
        return list(self._tracked_aggregates.values())
    
    def _track_aggregate(self, aggregate: User) -> None:
        """Track an aggregate for event collection."""
        self._tracked_aggregates[aggregate.id] = aggregate
    
    def _model_to_aggregate(self, model: UserModel) -> User:
        """Convert SQLAlchemy model to User aggregate.
        
        Args:
            model: SQLAlchemy model instance
            
        Returns:
            User aggregate
        """
        email = Email(value=model.email)
        profile = UserProfile(
            first_name=model.first_name,
            last_name=model.last_name,
            phone=model.phone,
            location=model.location,
            bio=model.bio
        )
        
        user = User(
            user_id=model.id,
            email=email,
            profile=profile,
            hashed_password=model.hashed_password,
            is_active=model.is_active,
            is_verified=model.is_verified,
            created_at=model.created_at,
            version=model.version
        )
        
        # Restore security state
        user._last_login = model.last_login
        user._failed_login_attempts = model.failed_login_attempts
        user._locked_until = model.locked_until
        
        return user
    
    def _aggregate_to_model(self, aggregate: User, model: Optional[UserModel] = None) -> UserModel:
        \"\"\"Convert User aggregate to SQLAlchemy model.
        
        Args:
            aggregate: User aggregate
            model: Existing model to update (optional)
            
        Returns:
            SQLAlchemy model instance
        \"\"\"
        if model is None:
            model = UserModel(id=aggregate.id)
        
        model.email = aggregate.email
        model.first_name = aggregate.profile.first_name
        model.last_name = aggregate.profile.last_name
        model.phone = aggregate.profile.phone
        model.location = aggregate.profile.location
        model.bio = aggregate.profile.bio
        model.hashed_password = aggregate._hashed_password
        model.is_active = aggregate.is_active
        model.is_verified = aggregate.is_verified
        model.created_at = aggregate.created_at
        model.updated_at = aggregate.updated_at
        model.last_login = aggregate._last_login
        model.failed_login_attempts = aggregate._failed_login_attempts
        model.locked_until = aggregate._locked_until
        model.version = aggregate.version
        
        return model
    
    async def add(self, entity: User) -> None:
        \"\"\"Add a new user to the repository.
        
        Args:
            entity: User aggregate to add
            
        Raises:
            IntegrityError: If user with same email already exists
        \"\"\"
        model = self._aggregate_to_model(entity)
        self.session.add(model)
        self._track_aggregate(entity)
        
        try:
            await self.session.flush()
        except IntegrityError as e:
            if \"email\" in str(e):
                raise ValueError(f\"User with email {entity.email} already exists\")
            raise
    
    async def get_by_id(self, entity_id: UUID) -> Optional[User]:
        \"\"\"Get a user by ID.
        
        Args:
            entity_id: User ID
            
        Returns:
            User if found, None otherwise
        \"\"\"
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == entity_id)
        )
        model = result.scalar_one_or_none()
        
        if model:
            user = self._model_to_aggregate(model)
            self._track_aggregate(user)
            return user
        
        return None
    
    async def update(self, entity: User) -> None:
        \"\"\"Update an existing user.
        
        Args:
            entity: User aggregate to update
            
        Raises:
            EntityNotFoundException: If user not found
            ConcurrencyException: If version conflict
        \"\"\"
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == entity.id)
        )
        model = result.scalar_one_or_none()
        
        if not model:
            raise EntityNotFoundException(f\"User {entity.id} not found\")
        
        # Check optimistic locking
        if model.version != entity.version:
            raise ConcurrencyException(
                f\"User {entity.id} has been modified by another process\"
            )
        
        self._aggregate_to_model(entity, model)
        self._track_aggregate(entity)
        
        try:
            await self.session.flush()
        except IntegrityError as e:
            if \"email\" in str(e):
                raise ValueError(f\"User with email {entity.email} already exists\")
            raise
    
    async def delete(self, entity_id: UUID) -> None:
        \"\"\"Delete a user.
        
        Args:
            entity_id: User ID to delete
            
        Raises:
            EntityNotFoundException: If user not found
        \"\"\"
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == entity_id)
        )
        model = result.scalar_one_or_none()
        
        if not model:
            raise EntityNotFoundException(f\"User {entity_id} not found\")
        
        await self.session.delete(model)
        await self.session.flush()
    
    async def list_all(self, limit: int = 100, offset: int = 0) -> List[User]:
        \"\"\"List all users.
        
        Args:
            limit: Maximum number of results
            offset: Number of results to skip
            
        Returns:
            List of users
        \"\"\"
        result = await self.session.execute(
            select(UserModel)
            .order_by(UserModel.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        models = result.scalars().all()
        
        users = [self._model_to_aggregate(model) for model in models]
        for user in users:
            self._track_aggregate(user)
        
        return users
    
    async def find_by_email(self, email: str) -> Optional[User]:
        \"\"\"Find a user by email address.
        
        Args:
            email: Email address to search for
            
        Returns:
            User if found, None otherwise
        \"\"\"
        result = await self.session.execute(
            select(UserModel).where(UserModel.email == email)
        )
        model = result.scalar_one_or_none()
        
        if model:
            user = self._model_to_aggregate(model)
            self._track_aggregate(user)
            return user
        
        return None
    
    async def email_exists(self, email: str) -> bool:
        \"\"\"Check if an email address is already registered.
        
        Args:
            email: Email address to check
            
        Returns:
            True if email exists
        \"\"\"
        result = await self.session.execute(
            select(exists().where(UserModel.email == email))
        )
        return result.scalar()
    
    async def find_active_users(
        self,
        limit: int = 100,
        offset: int = 0
    ) -> List[User]:
        \"\"\"Find all active users.
        
        Args:
            limit: Maximum number of results
            offset: Number of results to skip
            
        Returns:
            List of active users
        \"\"\"
        result = await self.session.execute(
            select(UserModel)
            .where(UserModel.is_active == True)
            .order_by(UserModel.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        models = result.scalars().all()
        
        users = [self._model_to_aggregate(model) for model in models]
        for user in users:
            self._track_aggregate(user)
        
        return users
    
    async def find_by_specification(
        self,
        specification: Specification[User],
        limit: int = 100,
        offset: int = 0
    ) -> List[User]:
        \"\"\"Find users matching a specification.
        
        Args:
            specification: Specification to match
            limit: Maximum number of results
            offset: Number of results to skip
            
        Returns:
            List of matching users
        \"\"\"
        query = select(UserModel)
        
        # Apply specification as SQL clause
        if hasattr(specification, 'to_sql_clause'):
            query = query.where(specification.to_sql_clause())
        
        query = query.order_by(UserModel.created_at.desc()).limit(limit).offset(offset)
        
        result = await self.session.execute(query)
        models = result.scalars().all()
        
        users = [self._model_to_aggregate(model) for model in models]
        for user in users:
            self._track_aggregate(user)
        
        return users
    
    async def count_by_specification(
        self,
        specification: Specification[User]
    ) -> int:
        \"\"\"Count users matching a specification.
        
        Args:
            specification: Specification to match
            
        Returns:
            Count of matching users
        \"\"\"
        query = select(func.count()).select_from(UserModel)
        
        # Apply specification as SQL clause
        if hasattr(specification, 'to_sql_clause'):
            query = query.where(specification.to_sql_clause())
        
        result = await self.session.execute(query)
        return result.scalar() or 0