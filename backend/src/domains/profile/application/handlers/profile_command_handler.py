"""Profile command handlers."""

from typing import Optional
from uuid import UUID
from src.shared.application.base_handler import BaseCommandHandler
from src.shared.infrastructure.unit_of_work import UnitOfWork
from ..commands.create_profile_command import CreateProfileCommand
from ..commands.update_profile_command import (
    UpdatePersonalInfoCommand, AddEducationCommand, UpdateEducationCommand, DeleteEducationCommand,
    AddWorkExperienceCommand, UpdateWorkExperienceCommand, DeleteWorkExperienceCommand,
    AddSkillCommand, UpdateSkillCommand, DeleteSkillCommand,
    AddCertificationCommand, UpdateCertificationCommand, DeleteCertificationCommand
)
from ..dtos.profile_dto import ProfileDto
from ...domain.profile_aggregate import UserProfile, PersonalInfo, Education, WorkExperience, Skill, Certification
from ...domain.profile_repository import ProfileRepository


class ProfileCommandHandler(BaseCommandHandler):
    """Handler for profile commands."""
    
    def __init__(self, profile_repository: ProfileRepository, uow: UnitOfWork):
        self.profile_repository = profile_repository
        self.uow = uow
    
    async def handle_create_profile(self, command: CreateProfileCommand) -> ProfileDto:
        """Handle create profile command."""
        async with self.uow:
            # Check if profile already exists
            existing_profile = await self.profile_repository.get_by_user_id(command.user_id)
            if existing_profile:
                raise ValueError("Profile already exists for this user")
            
            # Create domain objects
            personal_info = PersonalInfo(
                full_name=command.personal_info.full_name,
                email=command.personal_info.email,
                phone_number=command.personal_info.phone_number,
                location=command.personal_info.location,
                website=command.personal_info.website,
                linkedin=command.personal_info.linkedin,
                github=command.personal_info.github,
                summary=command.personal_info.summary
            )
            
            # Create profile aggregate
            profile = UserProfile.create(command.user_id, personal_info)
            
            # Save profile
            await self.profile_repository.save(profile)
            await self.uow.commit()
            
            return self._profile_to_dto(profile)
    
    async def handle_update_personal_info(self, command: UpdatePersonalInfoCommand) -> ProfileDto:
        """Handle update personal info command."""
        async with self.uow:
            profile = await self._get_profile_by_user_id(command.user_id)
            
            personal_info = PersonalInfo(
                full_name=command.personal_info.full_name,
                email=command.personal_info.email,
                phone_number=command.personal_info.phone_number,
                location=command.personal_info.location,
                website=command.personal_info.website,
                linkedin=command.personal_info.linkedin,
                github=command.personal_info.github,
                summary=command.personal_info.summary
            )
            
            profile.update_personal_info(personal_info)
            await self.profile_repository.save(profile)
            await self.uow.commit()
            
            return self._profile_to_dto(profile)
    
    async def handle_add_education(self, command: AddEducationCommand) -> ProfileDto:
        """Handle add education command."""
        async with self.uow:
            profile = await self._get_profile_by_user_id(command.user_id)
            
            education = Education(
                institution=command.education.institution,
                degree=command.education.degree,
                field_of_study=command.education.field_of_study,
                start_date=command.education.start_date,
                end_date=command.education.end_date,
                is_current=command.education.is_current,
                description=command.education.description,
                gpa=command.education.gpa
            )
            
            profile.add_education(education)
            await self.profile_repository.save(profile)
            await self.uow.commit()
            
            return self._profile_to_dto(profile)
    
    async def handle_add_work_experience(self, command: AddWorkExperienceCommand) -> ProfileDto:
        """Handle add work experience command."""
        async with self.uow:
            profile = await self._get_profile_by_user_id(command.user_id)
            
            work_experience = WorkExperience(
                company=command.work_experience.company,
                position=command.work_experience.position,
                location=command.work_experience.location,
                start_date=command.work_experience.start_date,
                end_date=command.work_experience.end_date,
                is_current=command.work_experience.is_current,
                description=command.work_experience.description,
                achievements=command.work_experience.achievements
            )
            
            profile.add_work_experience(work_experience)
            await self.profile_repository.save(profile)
            await self.uow.commit()
            
            return self._profile_to_dto(profile)
    
    async def handle_add_skill(self, command: AddSkillCommand) -> ProfileDto:
        """Handle add skill command."""
        async with self.uow:
            profile = await self._get_profile_by_user_id(command.user_id)
            
            skill = Skill(
                name=command.skill.name,
                category=command.skill.category,
                level=command.skill.level
            )
            
            profile.add_skill(skill)
            await self.profile_repository.save(profile)
            await self.uow.commit()
            
            return self._profile_to_dto(profile)
    
    async def handle_add_certification(self, command: AddCertificationCommand) -> ProfileDto:
        """Handle add certification command."""
        async with self.uow:
            profile = await self._get_profile_by_user_id(command.user_id)
            
            certification = Certification(
                name=command.certification.name,
                issuer=command.certification.issuer,
                issue_date=command.certification.issue_date,
                expiration_date=command.certification.expiration_date,
                credential_id=command.certification.credential_id,
                credential_url=command.certification.credential_url
            )
            
            profile.add_certification(certification)
            await self.profile_repository.save(profile)
            await self.uow.commit()
            
            return self._profile_to_dto(profile)
    
    async def _get_profile_by_user_id(self, user_id: str) -> UserProfile:
        """Get profile by user ID or raise error."""
        profile = await self.profile_repository.get_by_user_id(user_id)
        if not profile:
            raise ValueError("Profile not found")
        return profile
    
    def _profile_to_dto(self, profile: UserProfile) -> ProfileDto:
        """Convert profile aggregate to DTO."""
        from ..dtos.profile_dto import PersonalInfoDto, EducationDto, WorkExperienceDto, SkillDto, CertificationDto
        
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