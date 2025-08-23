"""Unit tests for OCR endpoints."""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from fastapi import UploadFile
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException
from io import BytesIO

from src.api.v1.profiles.ocr_endpoints import process_resume, ocr_health_check
from src.domains.profile.application.commands.process_resume_command import ProcessResumeCommand
from src.domains.profile.application.handlers.ocr_command_handler import OCRCommandHandler
from src.domains.profile.infrastructure.services.ocr_service import OCRService
from src.shared.application.base_handler import CommandResult
from src.shared.infrastructure.ai_service import AIService
from src.config.settings import Settings


@pytest.fixture
def mock_settings():
    """Create mock settings."""
    settings = Mock(spec=Settings)
    settings.llm_provider = "anthropic"
    settings.anthropic_api_key = "test-api-key"
    settings.openai_api_key = None
    return settings


@pytest.fixture
def mock_ai_service():
    """Create mock AI service."""
    return Mock(spec=AIService)


@pytest.fixture
def mock_ocr_service():
    """Create mock OCR service."""
    return Mock(spec=OCRService)


@pytest.fixture
def mock_ocr_handler():
    """Create mock OCR command handler."""
    handler = Mock(spec=OCRCommandHandler)
    handler.handle = AsyncMock()
    handler.get_extracted_data = Mock()
    return handler


@pytest.fixture
def sample_pdf_file():
    """Create a sample PDF file for testing."""
    pdf_content = b"%PDF-1.4 sample pdf content for testing"
    file_obj = BytesIO(pdf_content)
    
    upload_file = UploadFile(
        filename="john_doe_resume.pdf",
        file=file_obj,
        size=len(pdf_content)
    )
    upload_file.content_type = "application/pdf"
    
    return upload_file


@pytest.fixture
def sample_extracted_data():
    """Sample extracted data from OCR processing."""
    return {
        "personal_info": {
            "full_name": "John Doe",
            "email": "john.doe@example.com",
            "phone_number": "(555) 123-4567",
            "location": "San Francisco, CA",
            "summary": "Experienced software engineer"
        },
        "work_experience": [
            {
                "company": "TechCorp Inc.",
                "position": "Senior Software Engineer",
                "location": "San Francisco, CA",
                "start_date": "2020-01-01",
                "end_date": None,
                "is_current": True,
                "description": "Led development of microservices architecture"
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
            {"name": "JavaScript", "category": "technical", "level": "advanced"}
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


class TestProcessResumeEndpoint:
    """Test process resume endpoint."""

    @patch('src.api.v1.profiles.ocr_endpoints.OCRCommandHandler')
    @patch('src.api.v1.profiles.ocr_endpoints.create_ocr_service')
    @patch('src.api.v1.profiles.ocr_endpoints.create_ai_service')
    @patch('src.api.v1.profiles.ocr_endpoints.get_settings')
    @pytest.mark.asyncio
    async def test_process_resume_success(self, mock_get_settings, mock_create_ai_service, mock_create_ocr_service, mock_ocr_handler_class, sample_pdf_file, sample_extracted_data, mock_settings, mock_ai_service, mock_ocr_service):
        """Test successful resume processing."""
        # Arrange
        mock_get_settings.return_value = mock_settings
        mock_create_ai_service.return_value = mock_ai_service
        mock_create_ocr_service.return_value = mock_ocr_service
        
        mock_handler_instance = Mock()
        mock_handler_instance.handle = AsyncMock(return_value=CommandResult(success=True, message="Resume processed successfully"))
        mock_handler_instance.get_extracted_data.return_value = sample_extracted_data
        mock_ocr_handler_class.return_value = mock_handler_instance

        # Act
        response = await process_resume(file=sample_pdf_file, current_user_id="user123")

        # Assert
        assert isinstance(response, JSONResponse)
        assert response.status_code == 200
        
        # Parse response content
        import json
        response_data = json.loads(response.body.decode())
        
        assert response_data["success"] is True
        assert "data" in response_data
        assert "metadata" in response_data
        
        # Check data structure
        data = response_data["data"]
        assert data["personal_info"]["full_name"] == "John Doe"
        assert len(data["work_experience"]) == 1
        assert len(data["education"]) == 1
        assert len(data["skills"]) == 2
        assert len(data["certifications"]) == 1
        
        # Check metadata
        metadata = response_data["metadata"]
        assert metadata["filename"] == "john_doe_resume.pdf"
        assert metadata["user_id"] == "user123"

        # Verify handler was called correctly
        mock_handler_instance.handle.assert_called_once()
        call_args = mock_handler_instance.handle.call_args[0][0]
        assert isinstance(call_args, ProcessResumeCommand)
        assert call_args.user_id == "user123"
        assert call_args.filename == "john_doe_resume.pdf"
        assert call_args.content_type == "application/pdf"

    @patch('src.api.v1.profiles.ocr_endpoints.OCRCommandHandler')
    @patch('src.api.v1.profiles.ocr_endpoints.create_ocr_service')
    @patch('src.api.v1.profiles.ocr_endpoints.create_ai_service')
    @patch('src.api.v1.profiles.ocr_endpoints.get_settings')
    @pytest.mark.asyncio
    async def test_process_resume_invalid_file_type(self, mock_get_settings, mock_create_ai_service, mock_create_ocr_service, mock_ocr_handler_class, mock_settings):
        """Test processing with invalid file type."""
        # Arrange
        doc_content = b"Microsoft Word document content"
        file_obj = BytesIO(doc_content)
        
        upload_file = UploadFile(
            filename="resume.doc",
            file=file_obj,
            size=len(doc_content)
        )
        upload_file.content_type = "application/msword"

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await process_resume(file=upload_file, current_user_id="user123")
        
        assert exc_info.value.status_code == 400
        assert "Only PDF files are supported" in str(exc_info.value.detail)

    @patch('src.api.v1.profiles.ocr_endpoints.OCRCommandHandler')
    @patch('src.api.v1.profiles.ocr_endpoints.create_ocr_service')
    @patch('src.api.v1.profiles.ocr_endpoints.create_ai_service')
    @patch('src.api.v1.profiles.ocr_endpoints.get_settings')
    @pytest.mark.asyncio
    async def test_process_resume_handler_failure(self, mock_get_settings, mock_create_ai_service, mock_create_ocr_service, mock_ocr_handler_class, sample_pdf_file, mock_settings, mock_ai_service, mock_ocr_service):
        """Test handling of handler failure."""
        # Arrange
        mock_get_settings.return_value = mock_settings
        mock_create_ai_service.return_value = mock_ai_service
        mock_create_ocr_service.return_value = mock_ocr_service
        
        mock_handler_instance = Mock()
        mock_handler_instance.handle = AsyncMock(return_value=CommandResult(success=False, message="PDF parsing failed"))
        mock_ocr_handler_class.return_value = mock_handler_instance

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await process_resume(file=sample_pdf_file, current_user_id="user123")
        
        assert exc_info.value.status_code == 400
        assert exc_info.value.detail == "PDF parsing failed"

    @patch('src.api.v1.profiles.ocr_endpoints.OCRCommandHandler')
    @patch('src.api.v1.profiles.ocr_endpoints.create_ocr_service')
    @patch('src.api.v1.profiles.ocr_endpoints.create_ai_service')
    @patch('src.api.v1.profiles.ocr_endpoints.get_settings')
    @pytest.mark.asyncio
    async def test_process_resume_handler_failure_no_message(self, mock_get_settings, mock_create_ai_service, mock_create_ocr_service, mock_ocr_handler_class, sample_pdf_file, mock_settings, mock_ai_service, mock_ocr_service):
        """Test handling of handler failure with no error message."""
        # Arrange
        mock_get_settings.return_value = mock_settings
        mock_create_ai_service.return_value = mock_ai_service
        mock_create_ocr_service.return_value = mock_ocr_service
        
        mock_handler_instance = Mock()
        mock_handler_instance.handle = AsyncMock(return_value=CommandResult(success=False, message=None))
        mock_ocr_handler_class.return_value = mock_handler_instance

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await process_resume(file=sample_pdf_file, current_user_id="user123")
        
        assert exc_info.value.status_code == 400
        assert exc_info.value.detail == "Failed to process resume"

    @patch('src.api.v1.profiles.ocr_endpoints.OCRCommandHandler')
    @patch('src.api.v1.profiles.ocr_endpoints.create_ocr_service')
    @patch('src.api.v1.profiles.ocr_endpoints.create_ai_service')
    @patch('src.api.v1.profiles.ocr_endpoints.get_settings')
    @pytest.mark.asyncio
    async def test_process_resume_unexpected_exception(self, mock_get_settings, mock_create_ai_service, mock_create_ocr_service, mock_ocr_handler_class, sample_pdf_file, mock_settings, mock_ai_service, mock_ocr_service):
        """Test handling of unexpected exceptions."""
        # Arrange
        mock_get_settings.return_value = mock_settings
        mock_create_ai_service.return_value = mock_ai_service
        mock_create_ocr_service.return_value = mock_ocr_service
        
        mock_handler_instance = Mock()
        mock_handler_instance.handle = AsyncMock(side_effect=RuntimeError("Unexpected error"))
        mock_ocr_handler_class.return_value = mock_handler_instance

        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await process_resume(file=sample_pdf_file, current_user_id="user123")
        
        assert exc_info.value.status_code == 500
        assert "Unexpected error processing resume: Unexpected error" in exc_info.value.detail

    @pytest.mark.asyncio
    async def test_process_resume_file_without_filename(self):
        """Test processing file without filename."""
        # Arrange
        pdf_content = b"%PDF-1.4 sample pdf content"
        file_obj = BytesIO(pdf_content)
        
        upload_file = UploadFile(
            filename=None,  # No filename
            file=file_obj,
            size=len(pdf_content)
        )
        upload_file.content_type = "application/pdf"

        with patch('src.api.v1.profiles.ocr_endpoints.get_settings') as mock_get_settings, \
             patch('src.api.v1.profiles.ocr_endpoints.create_ai_service') as mock_create_ai_service, \
             patch('src.api.v1.profiles.ocr_endpoints.create_ocr_service') as mock_create_ocr_service, \
             patch('src.api.v1.profiles.ocr_endpoints.OCRCommandHandler') as mock_ocr_handler_class:

            # Setup mocks
            mock_settings = Mock()
            mock_get_settings.return_value = mock_settings
            mock_create_ai_service.return_value = Mock()
            mock_create_ocr_service.return_value = Mock()
            
            mock_handler_instance = Mock()
            mock_handler_instance.handle = AsyncMock(return_value=CommandResult(success=True))
            mock_handler_instance.get_extracted_data.return_value = {"personal_info": {"full_name": "Test"}, "work_experience": [], "education": [], "skills": [], "certifications": []}
            mock_ocr_handler_class.return_value = mock_handler_instance

            # Act
            response = await process_resume(file=upload_file, current_user_id="user123")

            # Assert
            assert isinstance(response, JSONResponse)
            
            # Parse response and check metadata uses default filename
            import json
            response_data = json.loads(response.body.decode())
            assert response_data["metadata"]["filename"] == "unknown.pdf"

    @pytest.mark.asyncio
    async def test_process_resume_file_without_content_type(self):
        """Test processing file without content type."""
        # Arrange
        pdf_content = b"%PDF-1.4 sample pdf content"
        file_obj = BytesIO(pdf_content)
        
        upload_file = UploadFile(
            filename="resume.pdf",
            file=file_obj,
            size=len(pdf_content)
        )
        upload_file.content_type = None  # No content type

        with patch('src.api.v1.profiles.ocr_endpoints.get_settings') as mock_get_settings, \
             patch('src.api.v1.profiles.ocr_endpoints.create_ai_service') as mock_create_ai_service, \
             patch('src.api.v1.profiles.ocr_endpoints.create_ocr_service') as mock_create_ocr_service, \
             patch('src.api.v1.profiles.ocr_endpoints.OCRCommandHandler') as mock_ocr_handler_class:

            # Setup mocks
            mock_settings = Mock()
            mock_get_settings.return_value = mock_settings
            mock_create_ai_service.return_value = Mock()
            mock_create_ocr_service.return_value = Mock()
            
            mock_handler_instance = Mock()
            mock_handler_instance.handle = AsyncMock(return_value=CommandResult(success=True))
            mock_handler_instance.get_extracted_data.return_value = {"personal_info": {"full_name": "Test"}, "work_experience": [], "education": [], "skills": [], "certifications": []}
            mock_ocr_handler_class.return_value = mock_handler_instance

            # Act
            response = await process_resume(file=upload_file, current_user_id="user123")

            # Assert
            assert isinstance(response, JSONResponse)
            
            # Verify handler was called with default content type
            mock_handler_instance.handle.assert_called_once()
            call_args = mock_handler_instance.handle.call_args[0][0]
            assert call_args.content_type == "application/pdf"


class TestOCRHealthCheckEndpoint:
    """Test OCR health check endpoint."""

    @patch('src.api.v1.profiles.ocr_endpoints.get_settings')
    @pytest.mark.asyncio
    async def test_health_check_anthropic_configured(self, mock_get_settings):
        """Test health check with Anthropic properly configured."""
        # Arrange
        mock_settings = Mock()
        mock_settings.llm_provider = "anthropic"
        mock_settings.anthropic_api_key = "test-anthropic-key"
        mock_settings.openai_api_key = None
        mock_get_settings.return_value = mock_settings

        # Act
        result = await ocr_health_check()

        # Assert
        assert result["status"] == "healthy"
        assert result["ai_provider"] == "anthropic"
        assert result["ai_configured"] is True

    @patch('src.api.v1.profiles.ocr_endpoints.get_settings')
    @pytest.mark.asyncio
    async def test_health_check_openai_configured(self, mock_get_settings):
        """Test health check with OpenAI properly configured."""
        # Arrange
        mock_settings = Mock()
        mock_settings.llm_provider = "openai"
        mock_settings.openai_api_key = "test-openai-key"
        mock_settings.anthropic_api_key = None
        mock_get_settings.return_value = mock_settings

        # Act
        result = await ocr_health_check()

        # Assert
        assert result["status"] == "healthy"
        assert result["ai_provider"] == "openai"
        assert result["ai_configured"] is True

    @patch('src.api.v1.profiles.ocr_endpoints.get_settings')
    @pytest.mark.asyncio
    async def test_health_check_anthropic_not_configured(self, mock_get_settings):
        """Test health check with Anthropic not configured."""
        # Arrange
        mock_settings = Mock()
        mock_settings.llm_provider = "anthropic"
        mock_settings.anthropic_api_key = None
        mock_settings.openai_api_key = None
        mock_get_settings.return_value = mock_settings

        # Act
        result = await ocr_health_check()

        # Assert
        assert result["status"] == "degraded"
        assert result["ai_provider"] == "anthropic"
        assert result["ai_configured"] is False

    @patch('src.api.v1.profiles.ocr_endpoints.get_settings')
    @pytest.mark.asyncio
    async def test_health_check_openai_not_configured(self, mock_get_settings):
        """Test health check with OpenAI not configured."""
        # Arrange
        mock_settings = Mock()
        mock_settings.llm_provider = "openai"
        mock_settings.openai_api_key = None
        mock_settings.anthropic_api_key = None
        mock_get_settings.return_value = mock_settings

        # Act
        result = await ocr_health_check()

        # Assert
        assert result["status"] == "degraded"
        assert result["ai_provider"] == "openai"
        assert result["ai_configured"] is False

    @patch('src.api.v1.profiles.ocr_endpoints.get_settings')
    @pytest.mark.asyncio
    async def test_health_check_empty_api_key(self, mock_get_settings):
        """Test health check with empty API key."""
        # Arrange
        mock_settings = Mock()
        mock_settings.llm_provider = "anthropic"
        mock_settings.anthropic_api_key = ""  # Empty string
        mock_settings.openai_api_key = None
        mock_get_settings.return_value = mock_settings

        # Act
        result = await ocr_health_check()

        # Assert
        assert result["status"] == "degraded"
        assert result["ai_configured"] is False

    @patch('src.api.v1.profiles.ocr_endpoints.get_settings')
    @pytest.mark.asyncio
    async def test_health_check_exception_handling(self, mock_get_settings):
        """Test health check exception handling."""
        # Arrange
        mock_get_settings.side_effect = Exception("Settings error")

        # Act
        result = await ocr_health_check()

        # Assert
        assert result["status"] == "unhealthy"
        assert "error" in result
        assert "Settings error" in result["error"]

    @patch('src.api.v1.profiles.ocr_endpoints.get_settings')
    @pytest.mark.asyncio
    async def test_health_check_unknown_provider(self, mock_get_settings):
        """Test health check with unknown AI provider."""
        # Arrange
        mock_settings = Mock()
        mock_settings.llm_provider = "unknown"
        mock_settings.anthropic_api_key = "test-key"
        mock_settings.openai_api_key = "test-key"
        mock_get_settings.return_value = mock_settings

        # Act
        result = await ocr_health_check()

        # Assert
        assert result["status"] == "degraded"
        assert result["ai_provider"] == "unknown"
        assert result["ai_configured"] is False

    @patch('src.api.v1.profiles.ocr_endpoints.get_settings')
    @pytest.mark.asyncio
    async def test_health_check_both_providers_configured(self, mock_get_settings):
        """Test health check when both providers have keys but only one is active."""
        # Arrange
        mock_settings = Mock()
        mock_settings.llm_provider = "anthropic"
        mock_settings.anthropic_api_key = "test-anthropic-key"
        mock_settings.openai_api_key = "test-openai-key"  # Both keys present
        mock_get_settings.return_value = mock_settings

        # Act
        result = await ocr_health_check()

        # Assert
        assert result["status"] == "healthy"
        assert result["ai_provider"] == "anthropic"  # Active provider
        assert result["ai_configured"] is True