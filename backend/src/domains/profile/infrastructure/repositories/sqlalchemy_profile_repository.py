"""SQLAlchemy implementation of Profile Repository."""
from typing import Optional
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from ...domain.profile_repository import ProfileRepository
from ...domain.profile_aggregate import UserProfile
from src.shared.infrastructure.database_models import (
    UserProfile as ProfileModel,
    Education as EducationModel,
    WorkExperience as WorkExperienceModel,
    Skill as SkillModel,
    Certification as CertificationModel
)


class SqlAlchemyProfileRepository(ProfileRepository):
    """SQLAlchemy implementation of the Profile repository."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, profile_id: str) -> Optional[UserProfile]:
        """Get profile by ID with all related data."""
        stmt = (
            select(ProfileModel)
            .where(ProfileModel.id == profile_id)
            .options(
                selectinload(ProfileModel.education),
                selectinload(ProfileModel.workExperience),
                selectinload(ProfileModel.skills),
                selectinload(ProfileModel.certifications)
            )
        )
        
        result = await self._session.execute(stmt)
        profile_model = result.scalar_one_or_none()
        
        if not profile_model:
            return None
            
        return self._model_to_domain(profile_model)

    async def get_by_user_id(self, user_id: str) -> Optional[UserProfile]:
        """Get profile by user ID with all related data."""
        stmt = (
            select(ProfileModel)
            .where(ProfileModel.userId == user_id)
            .options(
                selectinload(ProfileModel.education),
                selectinload(ProfileModel.workExperience),
                selectinload(ProfileModel.skills),
                selectinload(ProfileModel.certifications)
            )
        )
        
        result = await self._session.execute(stmt)
        profile_model = result.scalar_one_or_none()
        
        if not profile_model:
            return None
            
        return self._model_to_domain(profile_model)

    async def save(self, profile: UserProfile) -> None:
        """Save profile to database."""
        existing_stmt = select(ProfileModel).where(ProfileModel.id == profile.id)
        result = await self._session.execute(existing_stmt)
        existing_model = result.scalar_one_or_none()
        
        if existing_model:
            # Update existing
            self._update_model_from_domain(existing_model, profile)
        else:
            # Create new
            new_model = self._domain_to_model(profile)
            self._session.add(new_model)
        
        await self._session.commit()

    async def delete(self, profile_id: str) -> None:
        """Delete profile by ID."""
        stmt = select(ProfileModel).where(ProfileModel.id == profile_id)
        result = await self._session.execute(stmt)
        profile_model = result.scalar_one_or_none()
        
        if profile_model:
            await self._session.delete(profile_model)
            await self._session.commit()

    def _model_to_domain(self, model: ProfileModel) -> UserProfile:
        """Convert SQLAlchemy model to domain aggregate."""
        from ...domain.profile_aggregate import (
            PersonalInfo, Education, WorkExperience, Skill, Certification
        )
        
        # Convert personal info (includes all contact info)
        personal_info = PersonalInfo(
            full_name=model.fullName,
            email=model.email,
            phone_number=model.phoneNumber,
            location=model.location,
            website=model.website,
            linkedin=model.linkedin,
            github=model.github,
            summary=model.summary
        )
        
        # Convert education
        education_list = []
        for edu_model in model.education:
            education = Education(
                institution=edu_model.institution,
                degree=edu_model.degree,
                field_of_study=edu_model.fieldOfStudy,
                start_date=edu_model.startDate,
                end_date=edu_model.endDate,
                is_current=edu_model.isCurrent,
                description=edu_model.description,
                gpa=edu_model.gpa
            )
            education_list.append(education)
        
        # Convert work experience
        work_experience_list = []
        for work_model in model.workExperience:
            # Parse achievements JSON if exists
            achievements = []
            if work_model.achievements:
                import json
                try:
                    achievements = json.loads(work_model.achievements)
                except json.JSONDecodeError:
                    achievements = []
            
            work_exp = WorkExperience(
                company=work_model.company,
                position=work_model.position,
                location=work_model.location,
                start_date=work_model.startDate,
                end_date=work_model.endDate,
                is_current=work_model.isCurrent,
                description=work_model.description,
                achievements=achievements
            )
            work_experience_list.append(work_exp)
        
        # Convert skills
        skills_list = []
        for skill_model in model.skills:
            skill = Skill(
                name=skill_model.name,
                category=skill_model.category,
                level=skill_model.level
            )
            skills_list.append(skill)
        
        # Convert certifications
        certifications_list = []
        for cert_model in model.certifications:
            cert = Certification(
                name=cert_model.name,
                issuer=cert_model.issuer,
                issue_date=cert_model.issueDate,
                expiration_date=cert_model.expirationDate,
                credential_id=cert_model.credentialId,
                credential_url=cert_model.credentialUrl
            )
            certifications_list.append(cert)
        
        # Create domain aggregate using from_persistence method
        return UserProfile.from_persistence(
            id=model.id,
            user_id=model.userId,
            personal_info=personal_info,
            education=education_list,
            work_experience=work_experience_list,
            skills=skills_list,
            certifications=certifications_list,
            completion_percentage=model.completionPercentage,
            is_completed=model.isCompleted,
            created_at=model.createdAt,
            updated_at=model.updatedAt
        )

    def _domain_to_model(self, profile: UserProfile) -> ProfileModel:
        """Convert domain aggregate to SQLAlchemy model."""
        return ProfileModel(
            id=str(profile.id),
            userId=profile.user_id,
            fullName=profile.personal_info.full_name,
            email=profile.personal_info.email,
            phoneNumber=profile.personal_info.phone_number,
            location=profile.personal_info.location,
            website=profile.personal_info.website,
            linkedin=profile.personal_info.linkedin,
            github=profile.personal_info.github,
            summary=profile.personal_info.summary,
            completionPercentage=profile.completion_percentage,
            isCompleted=profile.is_completed,
            createdAt=profile.created_at,
            updatedAt=getattr(profile, '_updated_at', profile.created_at)
        )

    def _update_model_from_domain(self, model: ProfileModel, profile: UserProfile) -> None:
        """Update SQLAlchemy model from domain aggregate."""
        # Update basic fields
        model.fullName = profile.personal_info.full_name
        model.email = profile.personal_info.email
        model.phoneNumber = profile.personal_info.phone_number
        model.location = profile.personal_info.location
        model.website = profile.personal_info.website
        model.linkedin = profile.personal_info.linkedin
        model.github = profile.personal_info.github
        model.summary = profile.personal_info.summary
        model.completionPercentage = profile.completion_percentage
        model.isCompleted = profile.is_completed
        model.updatedAt = getattr(profile, '_updated_at', profile.created_at)
        
        # Note: Related entities (education, work experience, etc.) would need
        # more complex updating logic to handle adds/updates/deletes properly.
        # This would typically involve comparing existing vs new collections.