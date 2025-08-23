"""Profile query handlers."""

from typing import Optional
from uuid import UUID
from src.shared.application.base_handler import BaseQueryHandler
from ..queries.get_profile_query import GetProfileByIdQuery, GetProfileByUserIdQuery
from ..dtos.profile_dto import ProfileDto, PersonalInfoDto, EducationDto, WorkExperienceDto, SkillDto, CertificationDto
from ...domain.profile_repository import ProfileRepository
from ...domain.profile_aggregate import UserProfile


class ProfileQueryHandler(BaseQueryHandler):
    """Handler for profile queries."""
    
    def __init__(self, profile_repository: ProfileRepository):
        self.profile_repository = profile_repository
    
    async def handle_get_profile_by_id(self, query: GetProfileByIdQuery) -> Optional[ProfileDto]:
        """Handle get profile by ID query."""
        profile = await self.profile_repository.get_by_id(query.profile_id)
        if not profile:
            return None
        
        return self._profile_to_dto(profile)
    
    async def handle_get_profile_by_user_id(self, query: GetProfileByUserIdQuery) -> Optional[ProfileDto]:
        """Handle get profile by user ID query."""
        profile = await self.profile_repository.get_by_user_id(query.user_id)
        if not profile:
            return None
        
        return self._profile_to_dto(profile)
    
    def _profile_to_dto(self, profile: UserProfile) -> ProfileDto:
        """Convert profile aggregate to DTO."""
        personal_info_dto = PersonalInfoDto(
            full_name=profile.personal_info.full_name,
            email=profile.personal_info.email,
            phone_number=profile.personal_info.phone_number,
            location=profile.personal_info.location,
            website=profile.personal_info.website,
            linkedin=profile.personal_info.linkedin,
            github=profile.personal_info.github,
            summary=profile.personal_info.summary
        )
        
        education_dtos = []
        for i, edu in enumerate(profile.education):
            education_dtos.append(EducationDto(
                id=str(i),  # Using index as ID for simplicity
                institution=edu.institution,
                degree=edu.degree,
                field_of_study=edu.field_of_study,
                start_date=edu.start_date,
                end_date=edu.end_date,
                is_current=edu.is_current,
                description=edu.description,
                gpa=edu.gpa
            ))
        
        work_experience_dtos = []
        for i, work in enumerate(profile.work_experience):
            work_experience_dtos.append(WorkExperienceDto(
                id=str(i),  # Using index as ID for simplicity
                company=work.company,
                position=work.position,
                location=work.location,
                start_date=work.start_date,
                end_date=work.end_date,
                is_current=work.is_current,
                description=work.description,
                achievements=work.achievements
            ))
        
        skill_dtos = []
        for i, skill in enumerate(profile.skills):
            skill_dtos.append(SkillDto(
                id=str(i),  # Using index as ID for simplicity
                name=skill.name,
                category=skill.category,
                level=skill.level
            ))
        
        certification_dtos = []
        for i, cert in enumerate(profile.certifications):
            certification_dtos.append(CertificationDto(
                id=str(i),  # Using index as ID for simplicity
                name=cert.name,
                issuer=cert.issuer,
                issue_date=cert.issue_date,
                expiration_date=cert.expiration_date,
                credential_id=cert.credential_id,
                credential_url=cert.credential_url
            ))
        
        return ProfileDto(
            id=profile.id,
            user_id=profile.user_id,
            personal_info=personal_info_dto,
            education=education_dtos,
            work_experience=work_experience_dtos,
            skills=skill_dtos,
            certifications=certification_dtos,
            completion_percentage=profile.completion_percentage,
            is_completed=profile.is_completed,
            created_at=profile._created_at,
            updated_at=profile.updated_at
        )