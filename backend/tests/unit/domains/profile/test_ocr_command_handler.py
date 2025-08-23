"""Unit tests for OCR command handler."""

import pytest
from unittest.mock import Mock, AsyncMock

from src.domains.profile.application.handlers.ocr_command_handler import OCRCommandHandler
from src.domains.profile.application.commands.process_resume_command import ProcessResumeCommand
from src.domains.profile.infrastructure.services.ocr_service import (
    OCRService,
    ResumeData,
    PersonalInfo,
    WorkExperience,
    Education,
    Skill,
    Certification
)
from src.shared.application.base_handler import CommandResult


@pytest.fixture
def mock_ocr_service():
    """Create mock OCR service."""
    service = Mock(spec=OCRService)
    service.validate_pdf_file = Mock()
    service.process_pdf_resume = AsyncMock()
    return service


@pytest.fixture
def ocr_command_handler(mock_ocr_service):
    """Create OCR command handler with mocked dependencies."""
    return OCRCommandHandler(mock_ocr_service)


@pytest.fixture
def sample_process_resume_command():
    """Sample ProcessResumeCommand for testing."""
    return ProcessResumeCommand(
        user_id="user123",
        pdf_content=b"%PDF-1.4 sample pdf content",
        filename="john_doe_resume.pdf",
        content_type="application/pdf",
        file_size=1024
    )


@pytest.fixture
def sample_resume_data():
    """Sample ResumeData for testing."""
    personal_info = PersonalInfo(
        full_name="John Doe",
        email="john.doe@example.com",
        phone_number="(555) 123-4567",
        location="San Francisco, CA",
        summary="Experienced software engineer"
    )
    
    work_experience = [
        WorkExperience(
            company="TechCorp Inc.",
            position="Senior Software Engineer",
            location="San Francisco, CA",
            start_date="2020-01-01",
            is_current=True,
            description="Led development of microservices architecture"
        ),
        WorkExperience(
            company="StartupXYZ",
            position="Software Engineer", 
            location="San Francisco, CA",
            start_date="2018-06-01",
            end_date="2019-12-31",
            is_current=False,
            description="Built responsive web applications"
        )
    ]
    
    education = [
        Education(
            institution="University of California, Berkeley",
            degree="Bachelor of Science",
            field_of_study="Computer Science",
            location="Berkeley, CA",
            start_date="2014-09-01",
            end_date="2018-06-01",
            gpa="3.8"
        )
    ]
    
    skills = [
        Skill(name="Python", category="technical", level="advanced"),
        Skill(name="JavaScript", category="technical", level="advanced"),
        Skill(name="AWS", category="technical", level="intermediate"),
        Skill(name="Leadership", category="soft", level="advanced")
    ]
    
    certifications = [
        Certification(
            name="AWS Certified Solutions Architect - Associate",
            issuer="Amazon Web Services",
            issue_date="2021-01-01",
            expiration_date="2024-01-01"
        )
    ]
    
    return ResumeData(
        personal_info=personal_info,
        work_experience=work_experience,
        education=education,
        skills=skills,
        certifications=certifications
    )


class TestOCRCommandHandlerSuccess:
    """Test successful OCR command handler operations."""

    @pytest.mark.asyncio
    async def test_handle_process_resume_success(self, ocr_command_handler, mock_ocr_service, sample_process_resume_command, sample_resume_data):
        """Test successful resume processing."""
        # Arrange
        mock_ocr_service.process_pdf_resume.return_value = sample_resume_data

        # Act
        result = await ocr_command_handler.handle(sample_process_resume_command)

        # Assert
        assert isinstance(result, CommandResult)
        assert result.success is True
        assert result.message == "Resume processed successfully"

        # Verify service methods were called
        mock_ocr_service.validate_pdf_file.assert_called_once_with(
            content_type="application/pdf",
            file_size=1024
        )
        mock_ocr_service.process_pdf_resume.assert_called_once_with(b"%PDF-1.4 sample pdf content")

    @pytest.mark.asyncio
    async def test_get_extracted_data_after_success(self, ocr_command_handler, mock_ocr_service, sample_process_resume_command, sample_resume_data):
        """Test getting extracted data after successful processing."""
        # Arrange
        mock_ocr_service.process_pdf_resume.return_value = sample_resume_data
        
        # Act
        await ocr_command_handler.handle(sample_process_resume_command)
        extracted_data = ocr_command_handler.get_extracted_data()

        # Assert
        assert "personal_info" in extracted_data
        assert "work_experience" in extracted_data
        assert "education" in extracted_data
        assert "skills" in extracted_data
        assert "certifications" in extracted_data

        # Check personal info
        personal_info = extracted_data["personal_info"]
        assert personal_info["full_name"] == "John Doe"
        assert personal_info["email"] == "john.doe@example.com"
        assert personal_info["phone_number"] == "(555) 123-4567"
        assert personal_info["location"] == "San Francisco, CA"

        # Check work experience
        work_experience = extracted_data["work_experience"]
        assert len(work_experience) == 2
        assert work_experience[0]["company"] == "TechCorp Inc."
        assert work_experience[0]["position"] == "Senior Software Engineer"
        assert work_experience[0]["is_current"] is True
        assert work_experience[1]["company"] == "StartupXYZ"
        assert work_experience[1]["is_current"] is False

        # Check education
        education = extracted_data["education"]
        assert len(education) == 1
        assert education[0]["institution"] == "University of California, Berkeley"
        assert education[0]["degree"] == "Bachelor of Science"
        assert education[0]["field_of_study"] == "Computer Science"

        # Check skills
        skills = extracted_data["skills"]
        assert len(skills) == 4
        python_skill = next((s for s in skills if s["name"] == "Python"), None)
        assert python_skill is not None
        assert python_skill["category"] == "technical"
        assert python_skill["level"] == "advanced"
        
        leadership_skill = next((s for s in skills if s["name"] == "Leadership"), None)
        assert leadership_skill is not None
        assert leadership_skill["category"] == "soft"

        # Check certifications
        certifications = extracted_data["certifications"]
        assert len(certifications) == 1
        assert certifications[0]["name"] == "AWS Certified Solutions Architect - Associate"
        assert certifications[0]["issuer"] == "Amazon Web Services"

    @pytest.mark.asyncio
    async def test_get_extracted_data_with_none_values(self, ocr_command_handler, mock_ocr_service, sample_process_resume_command):
        """Test extracted data handling when some fields are None."""
        # Arrange
        minimal_resume_data = ResumeData(
            personal_info=PersonalInfo(full_name="Jane Smith", email=None),
            work_experience=[],
            education=[],
            skills=[],
            certifications=[]
        )
        mock_ocr_service.process_pdf_resume.return_value = minimal_resume_data
        
        # Act
        await ocr_command_handler.handle(sample_process_resume_command)
        extracted_data = ocr_command_handler.get_extracted_data()

        # Assert
        personal_info = extracted_data["personal_info"]
        assert personal_info["full_name"] == "Jane Smith"
        assert personal_info["email"] is None
        assert len(extracted_data["work_experience"]) == 0
        assert len(extracted_data["education"]) == 0
        assert len(extracted_data["skills"]) == 0
        assert len(extracted_data["certifications"]) == 0


class TestOCRCommandHandlerValidationErrors:
    """Test OCR command handler validation error handling."""

    @pytest.mark.asyncio
    async def test_handle_validation_error_invalid_file_type(self, ocr_command_handler, mock_ocr_service):
        """Test handling validation error for invalid file type."""
        # Arrange
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"some content",
            filename="resume.doc",
            content_type="application/msword",
            file_size=1024
        )
        mock_ocr_service.validate_pdf_file.side_effect = ValueError("Only PDF files are supported")

        # Act
        result = await ocr_command_handler.handle(command)

        # Assert
        assert isinstance(result, CommandResult)
        assert result.success is False
        assert result.message == "Only PDF files are supported"

        # Verify validation was called but processing was not
        mock_ocr_service.validate_pdf_file.assert_called_once()
        mock_ocr_service.process_pdf_resume.assert_not_called()

    @pytest.mark.asyncio
    async def test_handle_validation_error_file_too_large(self, ocr_command_handler, mock_ocr_service):
        """Test handling validation error for file too large."""
        # Arrange
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"large content",
            filename="resume.pdf",
            content_type="application/pdf",
            file_size=15 * 1024 * 1024  # 15MB
        )
        mock_ocr_service.validate_pdf_file.side_effect = ValueError("File too large")

        # Act
        result = await ocr_command_handler.handle(command)

        # Assert
        assert result.success is False
        assert result.message == "File too large"

    @pytest.mark.asyncio
    async def test_handle_validation_error_empty_file(self, ocr_command_handler, mock_ocr_service):
        """Test handling validation error for empty file."""
        # Arrange
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"",
            filename="resume.pdf",
            content_type="application/pdf",
            file_size=0
        )
        mock_ocr_service.validate_pdf_file.side_effect = ValueError("File is empty")

        # Act
        result = await ocr_command_handler.handle(command)

        # Assert
        assert result.success is False
        assert result.message == "File is empty"


class TestOCRCommandHandlerProcessingErrors:
    """Test OCR command handler processing error handling."""

    @pytest.mark.asyncio
    async def test_handle_pdf_processing_error(self, ocr_command_handler, mock_ocr_service, sample_process_resume_command):
        """Test handling PDF processing error."""
        # Arrange
        mock_ocr_service.process_pdf_resume.side_effect = Exception("PDF processing failed")

        # Act
        result = await ocr_command_handler.handle(sample_process_resume_command)

        # Assert
        assert result.success is False
        assert "Failed to process resume: PDF processing failed" in result.message

        # Verify validation passed but processing failed
        mock_ocr_service.validate_pdf_file.assert_called_once()
        mock_ocr_service.process_pdf_resume.assert_called_once()

    @pytest.mark.asyncio
    async def test_handle_ai_service_error(self, ocr_command_handler, mock_ocr_service, sample_process_resume_command):
        """Test handling AI service error."""
        # Arrange
        mock_ocr_service.process_pdf_resume.side_effect = ValueError("AI service failed to parse text")

        # Act
        result = await ocr_command_handler.handle(sample_process_resume_command)

        # Assert
        assert result.success is False
        assert result.message == "AI service failed to parse text"

    @pytest.mark.asyncio
    async def test_handle_unexpected_exception(self, ocr_command_handler, mock_ocr_service, sample_process_resume_command):
        """Test handling unexpected exceptions."""
        # Arrange
        mock_ocr_service.process_pdf_resume.side_effect = RuntimeError("Unexpected error")

        # Act
        result = await ocr_command_handler.handle(sample_process_resume_command)

        # Assert
        assert result.success is False
        assert "Failed to process resume: Unexpected error" in result.message


class TestOCRCommandHandlerDataExtraction:
    """Test OCR command handler data extraction and transformation."""

    @pytest.mark.asyncio
    async def test_extracted_data_structure(self, ocr_command_handler, mock_ocr_service, sample_process_resume_command, sample_resume_data):
        """Test that extracted data has the correct structure."""
        # Arrange
        mock_ocr_service.process_pdf_resume.return_value = sample_resume_data

        # Act
        await ocr_command_handler.handle(sample_process_resume_command)
        extracted_data = ocr_command_handler.get_extracted_data()

        # Assert - verify all required keys exist
        required_keys = ["personal_info", "work_experience", "education", "skills", "certifications"]
        for key in required_keys:
            assert key in extracted_data

        # Verify personal_info is a dict, not a list
        assert isinstance(extracted_data["personal_info"], dict)
        
        # Verify other sections are lists
        assert isinstance(extracted_data["work_experience"], list)
        assert isinstance(extracted_data["education"], list)
        assert isinstance(extracted_data["skills"], list)
        assert isinstance(extracted_data["certifications"], list)

    @pytest.mark.asyncio 
    async def test_get_extracted_data_before_processing(self, ocr_command_handler):
        """Test getting extracted data before any processing."""
        # Act
        extracted_data = ocr_command_handler.get_extracted_data()

        # Assert - should return empty dict initially
        assert extracted_data == {}

    @pytest.mark.asyncio
    async def test_extracted_data_persists_between_calls(self, ocr_command_handler, mock_ocr_service, sample_process_resume_command, sample_resume_data):
        """Test that extracted data persists between multiple get_extracted_data calls."""
        # Arrange
        mock_ocr_service.process_pdf_resume.return_value = sample_resume_data

        # Act
        await ocr_command_handler.handle(sample_process_resume_command)
        first_call = ocr_command_handler.get_extracted_data()
        second_call = ocr_command_handler.get_extracted_data()

        # Assert
        assert first_call == second_call
        assert first_call["personal_info"]["full_name"] == "John Doe"

    @pytest.mark.asyncio
    async def test_date_serialization_in_extracted_data(self, ocr_command_handler, mock_ocr_service, sample_process_resume_command):
        """Test that dates are properly serialized in extracted data."""
        # Arrange
        resume_data_with_dates = ResumeData(
            personal_info=PersonalInfo(full_name="John Doe"),
            work_experience=[
                WorkExperience(
                    company="TechCorp",
                    position="Engineer",
                    start_date=date(2020, 1, 15),
                    end_date=date(2023, 6, 30),
                    is_current=False
                )
            ],
            education=[
                Education(
                    institution="University",
                    degree="BS",
                    start_date=date(2016, 9, 1),
                    end_date=date(2020, 5, 15)
                )
            ],
            skills=[],
            certifications=[
                Certification(
                    name="AWS Cert",
                    issuer="AWS",
                    issue_date=date(2022, 3, 1),
                    expiration_date=date(2025, 3, 1)
                )
            ]
        )
        mock_ocr_service.process_pdf_resume.return_value = resume_data_with_dates

        # Act
        await ocr_command_handler.handle(sample_process_resume_command)
        extracted_data = ocr_command_handler.get_extracted_data()

        # Assert - dates should be serializable (converted to strings by Pydantic)
        work_exp = extracted_data["work_experience"][0]
        assert isinstance(work_exp["start_date"], (str, date))
        assert isinstance(work_exp["end_date"], (str, date))
        
        education = extracted_data["education"][0]
        assert isinstance(education["start_date"], (str, date))
        assert isinstance(education["end_date"], (str, date))
        
        certification = extracted_data["certifications"][0]
        assert isinstance(certification["issue_date"], (str, date))
        assert isinstance(certification["expiration_date"], (str, date))


class TestOCRCommandHandlerEdgeCases:
    """Test OCR command handler edge cases."""

    @pytest.mark.asyncio
    async def test_handle_command_with_special_characters_in_filename(self, ocr_command_handler, mock_ocr_service, sample_resume_data):
        """Test handling command with special characters in filename."""
        # Arrange
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"pdf content",
            filename="résumé_john-doe@company.pdf",
            content_type="application/pdf",
            file_size=1024
        )
        mock_ocr_service.process_pdf_resume.return_value = sample_resume_data

        # Act
        result = await ocr_command_handler.handle(command)

        # Assert
        assert result.success is True

    @pytest.mark.asyncio
    async def test_handle_command_with_none_filename(self, ocr_command_handler, mock_ocr_service, sample_resume_data):
        """Test handling command with None filename."""
        # Arrange
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"pdf content",
            filename=None,
            content_type="application/pdf",
            file_size=1024
        )
        mock_ocr_service.process_pdf_resume.return_value = sample_resume_data

        # Act
        result = await ocr_command_handler.handle(command)

        # Assert
        assert result.success is True

    @pytest.mark.asyncio
    async def test_handle_multiple_commands_sequentially(self, ocr_command_handler, mock_ocr_service, sample_resume_data):
        """Test handling multiple commands sequentially."""
        # Arrange
        command1 = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"pdf content 1",
            filename="resume1.pdf",
            content_type="application/pdf",
            file_size=1024
        )
        command2 = ProcessResumeCommand(
            user_id="user456", 
            pdf_content=b"pdf content 2",
            filename="resume2.pdf",
            content_type="application/pdf",
            file_size=2048
        )
        
        # Different resume data for second command
        resume_data2 = ResumeData(
            personal_info=PersonalInfo(full_name="Jane Smith"),
            work_experience=[],
            education=[],
            skills=[],
            certifications=[]
        )
        
        mock_ocr_service.process_pdf_resume.side_effect = [sample_resume_data, resume_data2]

        # Act
        result1 = await ocr_command_handler.handle(command1)
        extracted_data1 = ocr_command_handler.get_extracted_data()
        
        result2 = await ocr_command_handler.handle(command2)
        extracted_data2 = ocr_command_handler.get_extracted_data()

        # Assert
        assert result1.success is True
        assert result2.success is True
        
        # Verify that the second command's data overwrote the first
        assert extracted_data2["personal_info"]["full_name"] == "Jane Smith"
        assert extracted_data1["personal_info"]["full_name"] == "John Doe"  # This should still be from the first call
        
        # But the handler's current state should be from the second command
        current_data = ocr_command_handler.get_extracted_data()
        assert current_data["personal_info"]["full_name"] == "Jane Smith"