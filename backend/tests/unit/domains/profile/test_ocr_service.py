"""Unit tests for OCR service."""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime, date
import json

from src.domains.profile.infrastructure.services.ocr_service import (
    OCRService,
    ResumeData,
    PersonalInfo,
    WorkExperience,
    Education,
    Skill,
    Certification
)
from src.shared.infrastructure.ai_service import AIService


@pytest.fixture
def mock_ai_service():
    """Create mock AI service."""
    ai_service = Mock(spec=AIService)
    ai_service.generate_structured_response = AsyncMock()
    return ai_service


@pytest.fixture
def ocr_service(mock_ai_service):
    """Create OCR service with mocked dependencies."""
    return OCRService(mock_ai_service)


@pytest.fixture
def sample_pdf_content():
    """Sample PDF content as bytes."""
    return b"%PDF-1.4 fake pdf content for testing"


@pytest.fixture
def sample_extracted_text():
    """Sample extracted text from a resume."""
    return """
    John Doe
    Software Engineer
    john.doe@email.com | (555) 123-4567 | San Francisco, CA
    LinkedIn: linkedin.com/in/johndoe

    PROFESSIONAL SUMMARY
    Experienced software engineer with 5+ years of experience in full-stack development.
    Proficient in Python, JavaScript, and cloud technologies.

    WORK EXPERIENCE
    Senior Software Engineer | TechCorp Inc. | San Francisco, CA | Jan 2020 - Present
    • Led development of microservices architecture using Python and FastAPI
    • Improved system performance by 40% through optimization
    • Mentored junior developers

    Software Engineer | StartupXYZ | San Francisco, CA | Jun 2018 - Dec 2019
    • Built responsive web applications using React and Node.js
    • Collaborated with product team to deliver features
    • Implemented CI/CD pipelines

    EDUCATION
    Bachelor of Science in Computer Science
    University of California, Berkeley | Berkeley, CA | 2014-2018
    GPA: 3.8/4.0

    SKILLS
    Programming Languages: Python, JavaScript, TypeScript, Java
    Frameworks: FastAPI, React, Node.js, Django
    Cloud: AWS, Docker, Kubernetes
    Databases: PostgreSQL, MongoDB, Redis

    CERTIFICATIONS
    AWS Certified Solutions Architect - Associate | Amazon Web Services | 2021
    Expires: 2024
    """


@pytest.fixture
def sample_ai_response():
    """Sample AI service response with structured data."""
    return {
        "personal_info": {
            "full_name": "John Doe",
            "email": "john.doe@email.com",
            "phone_number": "(555) 123-4567",
            "location": "San Francisco, CA",
            "summary": "Experienced software engineer with 5+ years of experience in full-stack development. Proficient in Python, JavaScript, and cloud technologies."
        },
        "work_experience": [
            {
                "company": "TechCorp Inc.",
                "position": "Senior Software Engineer",
                "location": "San Francisco, CA",
                "start_date": "2020-01-01",
                "end_date": None,
                "is_current": True,
                "description": "Led development of microservices architecture using Python and FastAPI. Improved system performance by 40% through optimization. Mentored junior developers."
            },
            {
                "company": "StartupXYZ",
                "position": "Software Engineer", 
                "location": "San Francisco, CA",
                "start_date": "2018-06-01",
                "end_date": "2019-12-31",
                "is_current": False,
                "description": "Built responsive web applications using React and Node.js. Collaborated with product team to deliver features. Implemented CI/CD pipelines."
            }
        ],
        "education": [
            {
                "institution": "University of California, Berkeley",
                "degree": "Bachelor of Science",
                "field_of_study": "Computer Science",
                "location": "Berkeley, CA",
                "start_date": "2014-09-01",
                "end_date": "2018-06-01",
                "gpa": "3.8"
            }
        ],
        "skills": [
            {"name": "Python", "category": "technical", "level": "advanced"},
            {"name": "JavaScript", "category": "technical", "level": "advanced"},
            {"name": "TypeScript", "category": "technical", "level": "intermediate"},
            {"name": "Java", "category": "technical", "level": "intermediate"},
            {"name": "FastAPI", "category": "technical", "level": "advanced"},
            {"name": "React", "category": "technical", "level": "advanced"},
            {"name": "AWS", "category": "technical", "level": "advanced"}
        ],
        "certifications": [
            {
                "name": "AWS Certified Solutions Architect - Associate",
                "issuer": "Amazon Web Services",
                "issue_date": "2021-01-01",
                "expiration_date": "2024-01-01",
                "credential_id": None
            }
        ]
    }


class TestOCRServiceValidation:
    """Test OCR service file validation."""

    def test_validate_pdf_file_success(self, ocr_service):
        """Test successful PDF file validation."""
        # Act & Assert - should not raise
        ocr_service.validate_pdf_file(
            content_type="application/pdf",
            file_size=1024 * 1024  # 1MB
        )

    def test_validate_pdf_file_invalid_content_type(self, ocr_service):
        """Test validation with invalid content type."""
        with pytest.raises(ValueError, match="Only PDF files are supported"):
            ocr_service.validate_pdf_file(
                content_type="application/doc",
                file_size=1024
            )

    def test_validate_pdf_file_empty_content_type(self, ocr_service):
        """Test validation with empty content type."""
        with pytest.raises(ValueError, match="Only PDF files are supported"):
            ocr_service.validate_pdf_file(
                content_type="",
                file_size=1024
            )

    def test_validate_pdf_file_none_content_type(self, ocr_service):
        """Test validation with None content type."""
        with pytest.raises(ValueError, match="Only PDF files are supported"):
            ocr_service.validate_pdf_file(
                content_type=None,
                file_size=1024
            )

    def test_validate_pdf_file_too_large(self, ocr_service):
        """Test validation with file too large."""
        with pytest.raises(ValueError, match="File size too large"):
            ocr_service.validate_pdf_file(
                content_type="application/pdf",
                file_size=11 * 1024 * 1024  # 11MB
            )

    def test_validate_pdf_file_zero_size(self, ocr_service):
        """Test validation with zero file size."""
        with pytest.raises(ValueError, match="Empty file received"):
            ocr_service.validate_pdf_file(
                content_type="application/pdf",
                file_size=0
            )


class TestOCRServiceTextExtraction:
    """Test OCR service text extraction."""

    @patch('src.domains.profile.infrastructure.services.ocr_service.fitz')
    async def test_extract_text_from_pdf_success(self, mock_fitz, ocr_service, sample_pdf_content, sample_extracted_text):
        """Test successful text extraction from PDF."""
        # Arrange
        mock_doc = Mock()
        mock_page = Mock()
        mock_page.get_text.return_value = sample_extracted_text
        mock_doc.__iter__.return_value = [mock_page]
        mock_doc.__enter__.return_value = mock_doc
        mock_doc.__exit__.return_value = None
        mock_fitz.open.return_value = mock_doc

        # Act
        result = await ocr_service.extract_text_from_pdf(sample_pdf_content)

        # Assert
        assert result == sample_extracted_text
        mock_fitz.open.assert_called_once_with(stream=sample_pdf_content, filetype="pdf")
        mock_page.get_text.assert_called_once()

    @patch('src.domains.profile.infrastructure.services.ocr_service.fitz')
    async def test_extract_text_from_pdf_empty_content(self, mock_fitz, ocr_service):
        """Test text extraction from PDF with empty content."""
        # Arrange
        mock_doc = Mock()
        mock_doc.__iter__.return_value = []  # No pages
        mock_doc.__enter__.return_value = mock_doc
        mock_doc.__exit__.return_value = None
        mock_fitz.open.return_value = mock_doc

        # Act
        result = await ocr_service.extract_text_from_pdf(b"empty pdf")

        # Assert
        assert result == ""

    @patch('src.domains.profile.infrastructure.services.ocr_service.fitz')
    async def test_extract_text_from_pdf_exception(self, mock_fitz, ocr_service, sample_pdf_content):
        """Test text extraction when PDF parsing fails."""
        # Arrange
        mock_fitz.open.side_effect = Exception("PDF parsing error")

        # Act & Assert
        with pytest.raises(ValueError, match="Failed to extract text from PDF"):
            await ocr_service.extract_text_from_pdf(sample_pdf_content)


class TestOCRServiceTextParsing:
    """Test OCR service text parsing with AI."""

    async def test_parse_resume_text_success(self, ocr_service, mock_ai_service, sample_extracted_text, sample_ai_response):
        """Test successful resume text parsing."""
        # Arrange
        mock_ai_service.generate_structured_response.return_value = sample_ai_response

        # Act
        result = await ocr_service.parse_resume_text(sample_extracted_text)

        # Assert
        assert isinstance(result, ResumeData)
        
        # Check personal info
        assert result.personal_info.full_name == "John Doe"
        assert result.personal_info.email == "john.doe@email.com"
        assert result.personal_info.phone_number == "(555) 123-4567"
        assert result.personal_info.location == "San Francisco, CA"
        
        # Check work experience
        assert len(result.work_experience) == 2
        assert result.work_experience[0].company == "TechCorp Inc."
        assert result.work_experience[0].position == "Senior Software Engineer"
        assert result.work_experience[0].is_current is True
        
        # Check education
        assert len(result.education) == 1
        assert result.education[0].institution == "University of California, Berkeley"
        assert result.education[0].degree == "Bachelor of Science"
        
        # Check skills
        assert len(result.skills) == 7
        python_skill = next((s for s in result.skills if s.name == "Python"), None)
        assert python_skill is not None
        assert python_skill.category == "technical"
        assert python_skill.level == "advanced"
        
        # Check certifications
        assert len(result.certifications) == 1
        assert result.certifications[0].name == "AWS Certified Solutions Architect - Associate"
        assert result.certifications[0].issuer == "Amazon Web Services"

        # Verify AI service was called with correct prompt
        mock_ai_service.generate_structured_response.assert_called_once()
        call_args = mock_ai_service.generate_structured_response.call_args
        assert sample_extracted_text in call_args[0][0]  # Check prompt contains the text

    async def test_parse_resume_text_ai_service_failure(self, ocr_service, mock_ai_service, sample_extracted_text):
        """Test handling of AI service failure."""
        # Arrange
        mock_ai_service.generate_structured_response.side_effect = Exception("AI service error")

        # Act & Assert
        with pytest.raises(ValueError, match="Failed to parse resume text"):
            await ocr_service.parse_resume_text(sample_extracted_text)

    async def test_parse_resume_text_invalid_ai_response(self, ocr_service, mock_ai_service, sample_extracted_text):
        """Test handling of invalid AI response."""
        # Arrange
        invalid_response = {"invalid": "structure"}
        mock_ai_service.generate_structured_response.return_value = invalid_response

        # Act & Assert
        with pytest.raises(ValueError, match="Invalid AI response structure"):
            await ocr_service.parse_resume_text(sample_extracted_text)

    async def test_parse_resume_text_missing_personal_info(self, ocr_service, mock_ai_service, sample_extracted_text):
        """Test handling of AI response missing personal info."""
        # Arrange
        incomplete_response = {
            "work_experience": [],
            "education": [],
            "skills": [],
            "certifications": []
        }
        mock_ai_service.generate_structured_response.return_value = incomplete_response

        # Act & Assert
        with pytest.raises(ValueError, match="Invalid AI response structure"):
            await ocr_service.parse_resume_text(sample_extracted_text)


class TestOCRServiceFullWorkflow:
    """Test complete OCR service workflow."""

    @patch('src.domains.profile.infrastructure.services.ocr_service.fitz')
    async def test_process_pdf_resume_complete_workflow(self, mock_fitz, ocr_service, mock_ai_service, sample_pdf_content, sample_extracted_text, sample_ai_response):
        """Test complete PDF resume processing workflow."""
        # Arrange
        mock_doc = Mock()
        mock_page = Mock()
        mock_page.get_text.return_value = sample_extracted_text
        mock_doc.__iter__.return_value = [mock_page]
        mock_doc.__enter__.return_value = mock_doc
        mock_doc.__exit__.return_value = None
        mock_fitz.open.return_value = mock_doc
        
        mock_ai_service.generate_structured_response.return_value = sample_ai_response

        # Act
        result = await ocr_service.process_pdf_resume(sample_pdf_content)

        # Assert
        assert isinstance(result, ResumeData)
        assert result.personal_info.full_name == "John Doe"
        assert len(result.work_experience) == 2
        assert len(result.education) == 1
        assert len(result.skills) == 7
        assert len(result.certifications) == 1

        # Verify both extraction and parsing were called
        mock_fitz.open.assert_called_once()
        mock_ai_service.generate_structured_response.assert_called_once()


class TestOCRServiceDataModels:
    """Test OCR service data model validation."""

    def test_personal_info_model_validation(self):
        """Test PersonalInfo model validation."""
        # Valid data
        personal_info = PersonalInfo(
            full_name="John Doe",
            email="john@example.com",
            phone_number="555-123-4567",
            location="San Francisco, CA",
            summary="Software engineer with 5 years experience"
        )
        assert personal_info.full_name == "John Doe"
        assert personal_info.email == "john@example.com"

        # Test with minimal data
        minimal_info = PersonalInfo(full_name="Jane Doe")
        assert minimal_info.full_name == "Jane Doe"
        assert minimal_info.email is None

    def test_work_experience_model_validation(self):
        """Test WorkExperience model validation."""
        work_exp = WorkExperience(
            company="Google",
            position="Software Engineer",
            location="Mountain View, CA",
            start_date=date(2020, 1, 1),
            end_date=date(2023, 1, 1),
            is_current=False,
            description="Developed scalable systems"
        )
        assert work_exp.company == "Google"
        assert work_exp.position == "Software Engineer"
        assert work_exp.is_current is False

    def test_education_model_validation(self):
        """Test Education model validation."""
        education = Education(
            institution="MIT",
            degree="Bachelor of Science",
            field_of_study="Computer Science",
            location="Cambridge, MA",
            start_date=date(2016, 9, 1),
            end_date=date(2020, 6, 1),
            gpa="3.9"
        )
        assert education.institution == "MIT"
        assert education.degree == "Bachelor of Science"
        assert education.gpa == "3.9"

    def test_skill_model_validation(self):
        """Test Skill model validation."""
        skill = Skill(
            name="Python",
            category="technical",
            level="advanced"
        )
        assert skill.name == "Python"
        assert skill.category == "technical"
        assert skill.level == "advanced"

    def test_certification_model_validation(self):
        """Test Certification model validation."""
        cert = Certification(
            name="AWS Solutions Architect",
            issuer="Amazon Web Services",
            issue_date=date(2022, 1, 1),
            expiration_date=date(2025, 1, 1),
            credential_id="AWS-123456"
        )
        assert cert.name == "AWS Solutions Architect"
        assert cert.issuer == "Amazon Web Services"
        assert cert.credential_id == "AWS-123456"

    def test_resume_data_model_validation(self):
        """Test ResumeData model validation."""
        personal_info = PersonalInfo(full_name="John Doe")
        work_exp = [WorkExperience(company="Google", position="Engineer")]
        education = [Education(institution="MIT", degree="BS")]
        skills = [Skill(name="Python", category="technical")]
        certifications = [Certification(name="AWS Cert", issuer="AWS")]

        resume_data = ResumeData(
            personal_info=personal_info,
            work_experience=work_exp,
            education=education,
            skills=skills,
            certifications=certifications
        )
        
        assert resume_data.personal_info.full_name == "John Doe"
        assert len(resume_data.work_experience) == 1
        assert len(resume_data.education) == 1
        assert len(resume_data.skills) == 1
        assert len(resume_data.certifications) == 1


class TestOCRServiceErrorHandling:
    """Test OCR service error handling scenarios."""

    async def test_empty_text_parsing(self, ocr_service, mock_ai_service):
        """Test parsing empty or whitespace-only text."""
        # Arrange
        mock_ai_service.generate_structured_response.return_value = {
            "personal_info": {"full_name": ""},
            "work_experience": [],
            "education": [],
            "skills": [],
            "certifications": []
        }

        # Act
        result = await ocr_service.parse_resume_text("   ")

        # Assert - should handle empty input gracefully
        assert isinstance(result, ResumeData)

    async def test_malformed_dates_in_ai_response(self, ocr_service, mock_ai_service, sample_extracted_text):
        """Test handling of malformed dates in AI response."""
        # Arrange
        malformed_response = {
            "personal_info": {"full_name": "John Doe"},
            "work_experience": [{
                "company": "TechCorp",
                "position": "Engineer",
                "start_date": "invalid-date",
                "is_current": True
            }],
            "education": [],
            "skills": [],
            "certifications": []
        }
        mock_ai_service.generate_structured_response.return_value = malformed_response

        # Act & Assert
        with pytest.raises(ValueError, match="Invalid AI response structure"):
            await ocr_service.parse_resume_text(sample_extracted_text)