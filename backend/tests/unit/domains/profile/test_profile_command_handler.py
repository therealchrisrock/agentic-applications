"""Unit tests for ProfileCommandHandler."""

import pytest
from unittest.mock import Mock, AsyncMock
from datetime import datetime

from backend.src.domains.profile.application.handlers.profile_command_handler import ProfileCommandHandler
from backend.src.domains.profile.application.commands.create_profile_command import CreateProfileCommand
from backend.src.domains.profile.application.commands.update_profile_command import (
    UpdatePersonalInfoCommand, 
    AddEducationCommand,
    AddWorkExperienceCommand,
    AddSkillCommand,
    AddCertificationCommand
)
from backend.src.domains.profile.application.dtos.profile_dto import (
    PersonalInfoDto,
    EducationDto,
    WorkExperienceDto,
    SkillDto,
    CertificationDto
)
from backend.src.domains.profile.domain.profile_aggregate import (
    UserProfile,
    PersonalInfo,
    Education,
    WorkExperience,
    Skill,
    Certification
)
from backend.src.shared.infrastructure.unit_of_work import UnitOfWork


@pytest.fixture
def mock_repository():
    """Create mock profile repository."""
    repository = Mock()
    repository.get_by_user_id = AsyncMock()
    repository.save = AsyncMock()
    repository.get_by_id = AsyncMock()
    repository.delete = AsyncMock()
    return repository


@pytest.fixture
def mock_uow():
    """Create mock unit of work."""
    uow = Mock(spec=UnitOfWork)
    uow.__aenter__ = AsyncMock(return_value=uow)
    uow.__aexit__ = AsyncMock(return_value=None)
    uow.commit = AsyncMock()
    uow.rollback = AsyncMock()
    return uow


@pytest.fixture
def command_handler(mock_repository, mock_uow):
    """Create command handler with mocked dependencies."""
    return ProfileCommandHandler(mock_repository, mock_uow)


class TestCreateProfileCommand:
    """Test create profile command handler."""
    
    @pytest.mark.asyncio
    async def test_create_profile_success(self, command_handler, mock_repository, mock_uow):
        """Test successful profile creation."""
        # Arrange
        mock_repository.get_by_user_id.return_value = None  # No existing profile
        
        personal_info_dto = PersonalInfoDto(
            full_name="John Doe",
            email="john@example.com",
            phone_number="+1-555-0123"
        )
        
        command = CreateProfileCommand(
            user_id="user123",
            personal_info=personal_info_dto
        )
        
        # Act
        result = await command_handler.handle_create_profile(command)
        
        # Assert
        assert result.user_id == "user123"
        assert result.personal_info.full_name == "John Doe"
        assert result.personal_info.email == "john@example.com"
        
        # Verify repository calls
        mock_repository.get_by_user_id.assert_called_once_with("user123")
        mock_repository.save.assert_called_once()
        mock_uow.commit.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_create_profile_already_exists(self, command_handler, mock_repository, mock_uow):
        """Test profile creation when profile already exists."""
        # Arrange
        existing_profile = UserProfile.create("user123", PersonalInfo(full_name="Existing User"))
        mock_repository.get_by_user_id.return_value = existing_profile
        
        personal_info_dto = PersonalInfoDto(full_name="John Doe")
        command = CreateProfileCommand(
            user_id="user123",
            personal_info=personal_info_dto
        )
        
        # Act & Assert
        with pytest.raises(ValueError, match="Profile already exists for this user"):
            await command_handler.handle_create_profile(command)
        
        # Verify no save was attempted
        mock_repository.save.assert_not_called()
        mock_uow.commit.assert_not_called()


class TestUpdatePersonalInfoCommand:
    """Test update personal info command handler."""
    
    @pytest.mark.asyncio
    async def test_update_personal_info_success(self, command_handler, mock_repository, mock_uow):
        """Test successful personal info update."""
        # Arrange
        profile = UserProfile.create("user123", PersonalInfo(full_name="John Doe"))
        mock_repository.get_by_user_id.return_value = profile
        
        personal_info_dto = PersonalInfoDto(
            full_name="John Smith",
            email="john.smith@example.com",
            phone_number="+1-555-9999"
        )
        
        command = UpdatePersonalInfoCommand(
            user_id="user123",
            personal_info=personal_info_dto
        )
        
        # Act
        result = await command_handler.handle_update_personal_info(command)
        
        # Assert
        assert result.personal_info.full_name == "John Smith"
        assert result.personal_info.email == "john.smith@example.com"
        
        mock_repository.save.assert_called_once()
        mock_uow.commit.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_personal_info_profile_not_found(self, command_handler, mock_repository, mock_uow):
        """Test update when profile doesn't exist."""
        # Arrange
        mock_repository.get_by_user_id.return_value = None
        
        personal_info_dto = PersonalInfoDto(full_name="John Doe")
        command = UpdatePersonalInfoCommand(
            user_id="user123",
            personal_info=personal_info_dto
        )
        
        # Act & Assert
        with pytest.raises(ValueError, match="Profile not found"):
            await command_handler.handle_update_personal_info(command)


class TestAddEducationCommand:
    """Test add education command handler."""
    
    @pytest.mark.asyncio
    async def test_add_education_success(self, command_handler, mock_repository, mock_uow):
        """Test successful education addition."""
        # Arrange
        profile = UserProfile.create("user123", PersonalInfo(full_name="John Doe"))
        mock_repository.get_by_user_id.return_value = profile
        
        education_dto = EducationDto(
            institution="Stanford University",
            degree="Bachelor of Science",
            field_of_study="Computer Science",
            start_date=datetime(2018, 9, 1),
            end_date=datetime(2022, 6, 15)
        )
        
        command = AddEducationCommand(
            user_id="user123",
            education=education_dto
        )
        
        # Act
        result = await command_handler.handle_add_education(command)
        
        # Assert
        assert len(result.education) == 1
        assert result.education[0].institution == "Stanford University"
        assert result.education[0].degree == "Bachelor of Science"
        
        mock_repository.save.assert_called_once()
        mock_uow.commit.assert_called_once()


class TestAddWorkExperienceCommand:
    """Test add work experience command handler."""
    
    @pytest.mark.asyncio
    async def test_add_work_experience_success(self, command_handler, mock_repository, mock_uow):
        """Test successful work experience addition."""
        # Arrange
        profile = UserProfile.create("user123", PersonalInfo(full_name="John Doe"))
        mock_repository.get_by_user_id.return_value = profile
        
        work_dto = WorkExperienceDto(
            company="Google",
            position="Software Engineer",
            location="Mountain View, CA",
            start_date=datetime(2022, 7, 1),
            is_current=True,
            description="Working on search algorithms"
        )
        
        command = AddWorkExperienceCommand(
            user_id="user123",
            work_experience=work_dto
        )
        
        # Act
        result = await command_handler.handle_add_work_experience(command)
        
        # Assert
        assert len(result.work_experience) == 1
        assert result.work_experience[0].company == "Google"
        assert result.work_experience[0].position == "Software Engineer"
        
        mock_repository.save.assert_called_once()
        mock_uow.commit.assert_called_once()


class TestAddSkillCommand:
    """Test add skill command handler."""
    
    @pytest.mark.asyncio
    async def test_add_skill_success(self, command_handler, mock_repository, mock_uow):
        """Test successful skill addition."""
        # Arrange
        profile = UserProfile.create("user123", PersonalInfo(full_name="John Doe"))
        mock_repository.get_by_user_id.return_value = profile
        
        skill_dto = SkillDto(
            name="Python",
            category="technical",
            level="advanced"
        )
        
        command = AddSkillCommand(
            user_id="user123",
            skill=skill_dto
        )
        
        # Act
        result = await command_handler.handle_add_skill(command)
        
        # Assert
        assert len(result.skills) == 1
        assert result.skills[0].name == "Python"
        assert result.skills[0].category == "technical"
        
        mock_repository.save.assert_called_once()
        mock_uow.commit.assert_called_once()


class TestAddCertificationCommand:
    """Test add certification command handler."""
    
    @pytest.mark.asyncio
    async def test_add_certification_success(self, command_handler, mock_repository, mock_uow):
        """Test successful certification addition."""
        # Arrange
        profile = UserProfile.create("user123", PersonalInfo(full_name="John Doe"))
        mock_repository.get_by_user_id.return_value = profile
        
        cert_dto = CertificationDto(
            name="AWS Solutions Architect",
            issuer="Amazon Web Services",
            issue_date=datetime(2023, 1, 15),
            expiration_date=datetime(2026, 1, 15),
            credential_id="AWS-123456"
        )
        
        command = AddCertificationCommand(
            user_id="user123",
            certification=cert_dto
        )
        
        # Act
        result = await command_handler.handle_add_certification(command)
        
        # Assert
        assert len(result.certifications) == 1
        assert result.certifications[0].name == "AWS Solutions Architect"
        assert result.certifications[0].issuer == "Amazon Web Services"
        
        mock_repository.save.assert_called_once()
        mock_uow.commit.assert_called_once()


class TestProfileToDto:
    """Test profile to DTO conversion."""
    
    def test_profile_to_dto_conversion(self, command_handler):
        """Test that profile aggregate converts correctly to DTO."""
        # Arrange
        personal_info = PersonalInfo(
            full_name="John Doe",
            email="john@example.com",
            phone_number="+1-555-0123"
        )
        
        profile = UserProfile.create("user123", personal_info)
        
        # Add education
        education = Education(
            institution="Stanford",
            degree="BS",
            field_of_study="CS"
        )
        profile.add_education(education)
        
        # Add work experience
        work = WorkExperience(
            company="Google",
            position="Engineer"
        )
        profile.add_work_experience(work)
        
        # Add skill
        skill = Skill(name="Python", category="technical", level="advanced")
        profile.add_skill(skill)
        
        # Add certification
        cert = Certification(name="AWS Cert", issuer="AWS")
        profile.add_certification(cert)
        
        # Act
        dto = command_handler._profile_to_dto(profile)
        
        # Assert
        assert dto.user_id == "user123"
        assert dto.personal_info.full_name == "John Doe"
        assert dto.personal_info.email == "john@example.com"
        
        assert len(dto.education) == 1
        assert dto.education[0].institution == "Stanford"
        
        assert len(dto.work_experience) == 1
        assert dto.work_experience[0].company == "Google"
        
        assert len(dto.skills) == 1
        assert dto.skills[0].name == "Python"
        
        assert len(dto.certifications) == 1
        assert dto.certifications[0].name == "AWS Cert"
        
        assert dto.completion_percentage == profile.completion_percentage
        assert dto.is_completed == profile.is_completed