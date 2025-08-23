"""Integration tests for OCR functionality."""

import pytest
from unittest.mock import patch, Mock, AsyncMock
from httpx import AsyncClient
from fastapi import status
import json
from io import BytesIO

from src.api.main import app
from tests.test_fixtures import async_client, async_session


@pytest.fixture
def sample_pdf_content():
    """Sample PDF content for testing."""
    return b"""%PDF-1.4
1 0 obj
<<
/Type /Catalog
/Pages 2 0 R
>>
endobj

2 0 obj
<<
/Type /Pages
/Kids [3 0 R]
/Count 1
>>
endobj

3 0 obj
<<
/Type /Page
/Parent 2 0 R
/MediaBox [0 0 612 792]
/Resources <<
/Font <<
/F1 4 0 R
>>
>>
/Contents 5 0 R
>>
endobj

4 0 obj
<<
/Type /Font
/Subtype /Type1
/BaseFont /Helvetica
>>
endobj

5 0 obj
<<
/Length 44
>>
stream
BT
/F1 12 Tf
72 720 Td
(John Doe Resume) Tj
ET
endstream
endobj

xref
0 6
0000000000 65535 f 
0000000010 00000 n 
0000000079 00000 n 
0000000173 00000 n 
0000000301 00000 n 
0000000380 00000 n 
trailer
<<
/Size 6
/Root 1 0 R
>>
startxref
492
%%EOF"""


@pytest.fixture
def sample_resume_text():
    """Sample extracted resume text."""
    return """
    John Doe
    Software Engineer
    john.doe@email.com | (555) 123-4567 | San Francisco, CA

    PROFESSIONAL SUMMARY
    Experienced software engineer with 5+ years of experience in full-stack development.

    WORK EXPERIENCE
    Senior Software Engineer | TechCorp Inc. | San Francisco, CA | Jan 2020 - Present
    • Led development of microservices architecture
    • Improved system performance by 40%

    Software Engineer | StartupXYZ | San Francisco, CA | Jun 2018 - Dec 2019
    • Built responsive web applications using React
    • Collaborated with product team

    EDUCATION
    Bachelor of Science in Computer Science
    University of California, Berkeley | Berkeley, CA | 2014-2018

    SKILLS
    Programming Languages: Python, JavaScript, TypeScript
    Frameworks: FastAPI, React, Node.js
    Cloud: AWS, Docker, Kubernetes

    CERTIFICATIONS
    AWS Certified Solutions Architect - Associate | Amazon Web Services | 2021
    """


@pytest.fixture
def mock_ai_response():
    """Mock AI service response."""
    return {
        "personal_info": {
            "full_name": "John Doe",
            "email": "john.doe@email.com",
            "phone_number": "(555) 123-4567",
            "location": "San Francisco, CA",
            "summary": "Experienced software engineer with 5+ years of experience in full-stack development."
        },
        "work_experience": [
            {
                "company": "TechCorp Inc.",
                "position": "Senior Software Engineer",
                "location": "San Francisco, CA",
                "start_date": "2020-01-01",
                "end_date": None,
                "is_current": True,
                "description": "Led development of microservices architecture. Improved system performance by 40%."
            },
            {
                "company": "StartupXYZ",
                "position": "Software Engineer", 
                "location": "San Francisco, CA",
                "start_date": "2018-06-01",
                "end_date": "2019-12-31",
                "is_current": False,
                "description": "Built responsive web applications using React. Collaborated with product team."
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
                "gpa": None
            }
        ],
        "skills": [
            {"name": "Python", "category": "technical", "level": "advanced"},
            {"name": "JavaScript", "category": "technical", "level": "advanced"},
            {"name": "TypeScript", "category": "technical", "level": "intermediate"},
            {"name": "FastAPI", "category": "technical", "level": "advanced"},
            {"name": "React", "category": "technical", "level": "advanced"},
            {"name": "AWS", "category": "technical", "level": "intermediate"}
        ],
        "certifications": [
            {
                "name": "AWS Certified Solutions Architect - Associate",
                "issuer": "Amazon Web Services",
                "issue_date": "2021-01-01",
                "expiration_date": None,
                "credential_id": None
            }
        ]
    }


class TestOCREndToEndIntegration:
    """Test complete OCR workflow from API endpoint to response."""

    @patch('src.domains.profile.infrastructure.services.ocr_service.fitz')
    @patch('src.shared.infrastructure.ai_service.AIService.generate_structured_response')
    @patch('src.api.dependencies.jwt_service')
    @pytest.mark.asyncio
    async def test_complete_ocr_workflow_success(self, mock_jwt_service, mock_ai_generate, mock_fitz, async_client: AsyncClient, sample_pdf_content, sample_resume_text, mock_ai_response):
        """Test complete OCR workflow from file upload to structured response."""
        # Arrange - Mock dependencies
        
        # Mock JWT authentication
        mock_payload = Mock()
        mock_payload.user_id = "user123"
        mock_jwt_service.verify_token.return_value = mock_payload
        
        # Mock PDF text extraction
        mock_doc = Mock()
        mock_page = Mock()
        mock_page.get_text.return_value = sample_resume_text
        mock_doc.__iter__.return_value = [mock_page]
        mock_doc.__enter__.return_value = mock_doc
        mock_doc.__exit__.return_value = None
        mock_fitz.open.return_value = mock_doc
        
        # Mock AI service response
        mock_ai_generate.return_value = mock_ai_response

        # Prepare file upload
        files = {
            "file": ("john_doe_resume.pdf", BytesIO(sample_pdf_content), "application/pdf")
        }
        headers = {"Authorization": "Bearer test-token"}

        # Act
        response = await async_client.post("/api/v1/profiles/ocr/process-resume", files=files, headers=headers)

        # Assert
        assert response.status_code == status.HTTP_200_OK
        
        response_data = response.json()
        assert response_data["success"] is True
        assert "data" in response_data
        assert "metadata" in response_data

        # Verify data structure
        data = response_data["data"]
        assert data["personal_info"]["full_name"] == "John Doe"
        assert data["personal_info"]["email"] == "john.doe@email.com"
        assert len(data["work_experience"]) == 2
        assert len(data["education"]) == 1
        assert len(data["skills"]) == 6
        assert len(data["certifications"]) == 1

        # Verify metadata
        metadata = response_data["metadata"]
        assert metadata["filename"] == "john_doe_resume.pdf"
        assert metadata["user_id"] == "user123"

        # Verify that all components were called
        mock_fitz.open.assert_called_once()
        mock_ai_generate.assert_called_once()
        mock_jwt_service.verify_token.assert_called_once()

    @patch('src.api.dependencies.jwt_service')
    @pytest.mark.asyncio
    async def test_ocr_endpoint_unauthorized_access(self, mock_jwt_service, async_client: AsyncClient, sample_pdf_content):
        """Test OCR endpoint with unauthorized access."""
        # Arrange
        mock_jwt_service.verify_token.return_value = None
        
        files = {
            "file": ("resume.pdf", BytesIO(sample_pdf_content), "application/pdf")
        }
        headers = {"Authorization": "Bearer invalid-token"}

        # Act
        response = await async_client.post("/api/v1/profiles/ocr/process-resume", files=files, headers=headers)

        # Assert
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @patch('src.api.dependencies.jwt_service')
    @pytest.mark.asyncio
    async def test_ocr_endpoint_no_authorization_header(self, mock_jwt_service, async_client: AsyncClient, sample_pdf_content):
        """Test OCR endpoint without authorization header."""
        # Arrange
        files = {
            "file": ("resume.pdf", BytesIO(sample_pdf_content), "application/pdf")
        }

        # Act
        response = await async_client.post("/api/v1/profiles/ocr/process-resume", files=files)

        # Assert
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @patch('src.api.dependencies.jwt_service')
    @pytest.mark.asyncio
    async def test_ocr_endpoint_invalid_file_type(self, mock_jwt_service, async_client: AsyncClient):
        """Test OCR endpoint with invalid file type."""
        # Arrange
        mock_payload = Mock()
        mock_payload.user_id = "user123"
        mock_jwt_service.verify_token.return_value = mock_payload
        
        # Text file instead of PDF
        text_content = b"This is not a PDF file"
        files = {
            "file": ("resume.txt", BytesIO(text_content), "text/plain")
        }
        headers = {"Authorization": "Bearer test-token"}

        # Act
        response = await async_client.post("/api/v1/profiles/ocr/process-resume", files=files, headers=headers)

        # Assert
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        response_data = response.json()
        assert "Only PDF files are supported" in response_data["detail"]

    @patch('src.domains.profile.infrastructure.services.ocr_service.fitz')
    @patch('src.api.dependencies.jwt_service')
    @pytest.mark.asyncio
    async def test_ocr_pdf_extraction_failure(self, mock_jwt_service, mock_fitz, async_client: AsyncClient, sample_pdf_content):
        """Test OCR workflow when PDF extraction fails."""
        # Arrange
        mock_payload = Mock()
        mock_payload.user_id = "user123"
        mock_jwt_service.verify_token.return_value = mock_payload
        
        # Mock PDF extraction failure
        mock_fitz.open.side_effect = Exception("PDF parsing error")
        
        files = {
            "file": ("corrupted.pdf", BytesIO(sample_pdf_content), "application/pdf")
        }
        headers = {"Authorization": "Bearer test-token"}

        # Act
        response = await async_client.post("/api/v1/profiles/ocr/process-resume", files=files, headers=headers)

        # Assert
        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        response_data = response.json()
        assert "Unexpected error processing resume" in response_data["detail"]

    @patch('src.domains.profile.infrastructure.services.ocr_service.fitz')
    @patch('src.shared.infrastructure.ai_service.AIService.generate_structured_response')
    @patch('src.api.dependencies.jwt_service')
    @pytest.mark.asyncio
    async def test_ocr_ai_service_failure(self, mock_jwt_service, mock_ai_generate, mock_fitz, async_client: AsyncClient, sample_pdf_content, sample_resume_text):
        """Test OCR workflow when AI service fails."""
        # Arrange
        mock_payload = Mock()
        mock_payload.user_id = "user123"
        mock_jwt_service.verify_token.return_value = mock_payload
        
        # Mock successful PDF extraction
        mock_doc = Mock()
        mock_page = Mock()
        mock_page.get_text.return_value = sample_resume_text
        mock_doc.__iter__.return_value = [mock_page]
        mock_doc.__enter__.return_value = mock_doc
        mock_doc.__exit__.return_value = None
        mock_fitz.open.return_value = mock_doc
        
        # Mock AI service failure
        mock_ai_generate.side_effect = Exception("AI service error")
        
        files = {
            "file": ("resume.pdf", BytesIO(sample_pdf_content), "application/pdf")
        }
        headers = {"Authorization": "Bearer test-token"}

        # Act
        response = await async_client.post("/api/v1/profiles/ocr/process-resume", files=files, headers=headers)

        # Assert
        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        response_data = response.json()
        assert "Unexpected error processing resume" in response_data["detail"]

    @pytest.mark.asyncio
    async def test_ocr_health_check_endpoint(self, async_client: AsyncClient):
        """Test OCR health check endpoint."""
        # Act
        response = await async_client.get("/api/v1/profiles/ocr/health")

        # Assert
        assert response.status_code == status.HTTP_200_OK
        response_data = response.json()
        
        # Check response structure
        assert "status" in response_data
        assert "ai_provider" in response_data
        assert "ai_configured" in response_data
        
        # Status should be one of the expected values
        assert response_data["status"] in ["healthy", "degraded", "unhealthy"]


class TestOCRIntegrationWithDifferentFileTypes:
    """Test OCR integration with various file scenarios."""

    @patch('src.api.dependencies.jwt_service')
    @pytest.mark.asyncio
    async def test_ocr_with_empty_file(self, mock_jwt_service, async_client: AsyncClient):
        """Test OCR with empty file."""
        # Arrange
        mock_payload = Mock()
        mock_payload.user_id = "user123"
        mock_jwt_service.verify_token.return_value = mock_payload
        
        empty_content = b""
        files = {
            "file": ("empty.pdf", BytesIO(empty_content), "application/pdf")
        }
        headers = {"Authorization": "Bearer test-token"}

        # Act
        response = await async_client.post("/api/v1/profiles/ocr/process-resume", files=files, headers=headers)

        # Assert
        assert response.status_code in [status.HTTP_400_BAD_REQUEST, status.HTTP_500_INTERNAL_SERVER_ERROR]

    @patch('src.api.dependencies.jwt_service')
    @pytest.mark.asyncio
    async def test_ocr_with_large_file(self, mock_jwt_service, async_client: AsyncClient):
        """Test OCR with large file."""
        # Arrange
        mock_payload = Mock()
        mock_payload.user_id = "user123"
        mock_jwt_service.verify_token.return_value = mock_payload
        
        # Create a large file (12MB)
        large_content = b"x" * (12 * 1024 * 1024)
        files = {
            "file": ("large_resume.pdf", BytesIO(large_content), "application/pdf")
        }
        headers = {"Authorization": "Bearer test-token"}

        # Act
        response = await async_client.post("/api/v1/profiles/ocr/process-resume", files=files, headers=headers)

        # Assert - Should be rejected for being too large
        assert response.status_code in [status.HTTP_400_BAD_REQUEST, status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, status.HTTP_500_INTERNAL_SERVER_ERROR]

    @patch('src.domains.profile.infrastructure.services.ocr_service.fitz')
    @patch('src.shared.infrastructure.ai_service.AIService.generate_structured_response')
    @patch('src.api.dependencies.jwt_service')
    @pytest.mark.asyncio
    async def test_ocr_with_minimal_resume_data(self, mock_jwt_service, mock_ai_generate, mock_fitz, async_client: AsyncClient, sample_pdf_content):
        """Test OCR with minimal resume data (only name)."""
        # Arrange
        mock_payload = Mock()
        mock_payload.user_id = "user123"
        mock_jwt_service.verify_token.return_value = mock_payload
        
        # Mock minimal text extraction
        minimal_text = "John Doe\nSoftware Engineer\n"
        mock_doc = Mock()
        mock_page = Mock()
        mock_page.get_text.return_value = minimal_text
        mock_doc.__iter__.return_value = [mock_page]
        mock_doc.__enter__.return_value = mock_doc
        mock_doc.__exit__.return_value = None
        mock_fitz.open.return_value = mock_doc
        
        # Mock minimal AI response
        minimal_response = {
            "personal_info": {"full_name": "John Doe"},
            "work_experience": [],
            "education": [],
            "skills": [],
            "certifications": []
        }
        mock_ai_generate.return_value = minimal_response
        
        files = {
            "file": ("minimal_resume.pdf", BytesIO(sample_pdf_content), "application/pdf")
        }
        headers = {"Authorization": "Bearer test-token"}

        # Act
        response = await async_client.post("/api/v1/profiles/ocr/process-resume", files=files, headers=headers)

        # Assert
        assert response.status_code == status.HTTP_200_OK
        response_data = response.json()
        
        assert response_data["success"] is True
        assert response_data["data"]["personal_info"]["full_name"] == "John Doe"
        assert len(response_data["data"]["work_experience"]) == 0
        assert len(response_data["data"]["education"]) == 0
        assert len(response_data["data"]["skills"]) == 0
        assert len(response_data["data"]["certifications"]) == 0

    @patch('src.domains.profile.infrastructure.services.ocr_service.fitz')
    @patch('src.shared.infrastructure.ai_service.AIService.generate_structured_response')
    @patch('src.api.dependencies.jwt_service')
    @pytest.mark.asyncio
    async def test_ocr_with_special_characters_in_content(self, mock_jwt_service, mock_ai_generate, mock_fitz, async_client: AsyncClient, sample_pdf_content):
        """Test OCR with special characters and Unicode in resume content."""
        # Arrange
        mock_payload = Mock()
        mock_payload.user_id = "user123"
        mock_jwt_service.verify_token.return_value = mock_payload
        
        # Text with special characters
        special_text = """
        José María González
        Développeur Senior • 资深工程师
        josé.maría@empresa.com | +33 1 23 45 67 89
        
        EXPÉRIENCE PROFESSIONNELLE
        Développeur Senior @ Société Française | Paris, FR | 2020-présent
        • Développement d'applications web modernes
        • Amélioration des performances de 50%
        
        COMPÉTENCES
        Langages: Python, JavaScript, 中文
        """
        
        mock_doc = Mock()
        mock_page = Mock()
        mock_page.get_text.return_value = special_text
        mock_doc.__iter__.return_value = [mock_page]
        mock_doc.__enter__.return_value = mock_doc
        mock_doc.__exit__.return_value = None
        mock_fitz.open.return_value = mock_doc
        
        # Mock AI response with Unicode
        unicode_response = {
            "personal_info": {
                "full_name": "José María González",
                "email": "josé.maría@empresa.com",
                "phone_number": "+33 1 23 45 67 89"
            },
            "work_experience": [
                {
                    "company": "Société Française",
                    "position": "Développeur Senior",
                    "location": "Paris, FR",
                    "start_date": "2020-01-01",
                    "is_current": True,
                    "description": "Développement d'applications web modernes"
                }
            ],
            "education": [],
            "skills": [
                {"name": "Python", "category": "technical", "level": "advanced"},
                {"name": "中文", "category": "language", "level": "native"}
            ],
            "certifications": []
        }
        mock_ai_generate.return_value = unicode_response
        
        files = {
            "file": ("résumé_josé.pdf", BytesIO(sample_pdf_content), "application/pdf")
        }
        headers = {"Authorization": "Bearer test-token"}

        # Act
        response = await async_client.post("/api/v1/profiles/ocr/process-resume", files=files, headers=headers)

        # Assert
        assert response.status_code == status.HTTP_200_OK
        response_data = response.json()
        
        assert response_data["success"] is True
        assert response_data["data"]["personal_info"]["full_name"] == "José María González"
        assert "josé.maría@empresa.com" in response_data["data"]["personal_info"]["email"]
        assert response_data["metadata"]["filename"] == "résumé_josé.pdf"


class TestOCRIntegrationErrorScenarios:
    """Test OCR integration error handling scenarios."""

    @patch('src.config.settings.get_settings')
    @pytest.mark.asyncio
    async def test_ocr_health_check_with_missing_config(self, mock_get_settings, async_client: AsyncClient):
        """Test health check when configuration is missing."""
        # Arrange
        mock_settings = Mock()
        mock_settings.llm_provider = "anthropic"
        mock_settings.anthropic_api_key = None
        mock_settings.openai_api_key = None
        mock_get_settings.return_value = mock_settings

        # Act
        response = await async_client.get("/api/v1/profiles/ocr/health")

        # Assert
        assert response.status_code == status.HTTP_200_OK
        response_data = response.json()
        assert response_data["status"] == "degraded"
        assert response_data["ai_configured"] is False

    @patch('src.config.settings.get_settings')
    @pytest.mark.asyncio
    async def test_ocr_health_check_with_settings_error(self, mock_get_settings, async_client: AsyncClient):
        """Test health check when settings retrieval fails."""
        # Arrange
        mock_get_settings.side_effect = Exception("Settings error")

        # Act
        response = await async_client.get("/api/v1/profiles/ocr/health")

        # Assert
        assert response.status_code == status.HTTP_200_OK
        response_data = response.json()
        assert response_data["status"] == "unhealthy"
        assert "error" in response_data

    @patch('src.api.dependencies.jwt_service')
    @pytest.mark.asyncio
    async def test_ocr_missing_file_parameter(self, mock_jwt_service, async_client: AsyncClient):
        """Test OCR endpoint when file parameter is missing."""
        # Arrange
        mock_payload = Mock()
        mock_payload.user_id = "user123"
        mock_jwt_service.verify_token.return_value = mock_payload
        
        headers = {"Authorization": "Bearer test-token"}

        # Act - Send request without file
        response = await async_client.post("/api/v1/profiles/ocr/process-resume", headers=headers)

        # Assert
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY