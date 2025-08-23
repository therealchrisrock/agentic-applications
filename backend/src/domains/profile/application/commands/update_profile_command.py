"""Update profile commands."""

from dataclasses import dataclass
from typing import Optional
from src.shared.application.base_command import BaseCommand
from ..dtos.profile_dto import PersonalInfoDto, EducationDto, WorkExperienceDto, SkillDto, CertificationDto


@dataclass
class UpdatePersonalInfoCommand(BaseCommand):
    """Command to update personal information."""
    
    user_id: str
    personal_info: PersonalInfoDto


@dataclass
class AddEducationCommand(BaseCommand):
    """Command to add education entry."""
    
    user_id: str
    education: EducationDto


@dataclass
class UpdateEducationCommand(BaseCommand):
    """Command to update education entry."""
    
    user_id: str
    education_id: str
    education: EducationDto


@dataclass
class DeleteEducationCommand(BaseCommand):
    """Command to delete education entry."""
    
    user_id: str
    education_id: str


@dataclass
class AddWorkExperienceCommand(BaseCommand):
    """Command to add work experience entry."""
    
    user_id: str
    work_experience: WorkExperienceDto


@dataclass
class UpdateWorkExperienceCommand(BaseCommand):
    """Command to update work experience entry."""
    
    user_id: str
    work_experience_id: str
    work_experience: WorkExperienceDto


@dataclass
class DeleteWorkExperienceCommand(BaseCommand):
    """Command to delete work experience entry."""
    
    user_id: str
    work_experience_id: str


@dataclass
class AddSkillCommand(BaseCommand):
    """Command to add skill."""
    
    user_id: str
    skill: SkillDto


@dataclass
class UpdateSkillCommand(BaseCommand):
    """Command to update skill."""
    
    user_id: str
    skill_id: str
    skill: SkillDto


@dataclass
class DeleteSkillCommand(BaseCommand):
    """Command to delete skill."""
    
    user_id: str
    skill_id: str


@dataclass
class AddCertificationCommand(BaseCommand):
    """Command to add certification."""
    
    user_id: str
    certification: CertificationDto


@dataclass
class UpdateCertificationCommand(BaseCommand):
    """Command to update certification."""
    
    user_id: str
    certification_id: str
    certification: CertificationDto


@dataclass
class DeleteCertificationCommand(BaseCommand):
    """Command to delete certification."""
    
    user_id: str
    certification_id: str