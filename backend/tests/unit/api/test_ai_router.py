"""
Unit tests for AI router endpoints.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4
from fastapi import HTTPException
from httpx import AsyncClient

from src.api.v1.ai.ai_router import (
    router,
    EnhanceResumeRequest,
    OptimizeResumeRequest,
    GenerateSummaryRequest,
    BulkEnhanceRequest,
    get_ai_service,
    get_enhancement_service
)
from src.domains.resume.application.services.resume_enhancement_service import ResumeEnhancementService
from src.shared.infrastructure.ai_service import AIService


class TestAIRouterModels:
    """Test Pydantic models for AI router requests."""
    
    def test_enhance_resume_request_basic(self):
        """Test basic EnhanceResumeRequest creation."""
        request = EnhanceResumeRequest(
            resume_id="test-id",
            job_description="Software Engineer position"
        )
        
        assert request.resume_id == "test-id"
        assert request.job_description == "Software Engineer position"
        assert request.tone == "professional"  # default
    
    def test_enhance_resume_request_with_tone(self):
        """Test EnhanceResumeRequest with custom tone."""
        request = EnhanceResumeRequest(
            resume_id="test-id",
            tone="casual"
        )
        
        assert request.tone == "casual"
        assert request.job_description is None  # default
    
    def test_optimize_resume_request(self):
        """Test OptimizeResumeRequest creation."""
        request = OptimizeResumeRequest(
            resume_id="test-id",
            job_description="Python Developer role",
            create_optimized_version=True
        )
        
        assert request.resume_id == "test-id"
        assert request.job_description == "Python Developer role"
        assert request.create_optimized_version is True
    
    def test_generate_summary_request(self):
        """Test GenerateSummaryRequest creation."""
        profile_data = {"name": "John Doe", "skills": ["Python"]}
        request = GenerateSummaryRequest(profile_data=profile_data)
        
        assert request.profile_data == profile_data
    
    def test_bulk_enhance_request(self):
        """Test BulkEnhanceRequest creation."""
        request = BulkEnhanceRequest(
            resume_ids=["id1", "id2"],
            enhancement_options={"tone": "professional"}
        )
        
        assert request.resume_ids == ["id1", "id2"]
        assert request.enhancement_options == {"tone": "professional"}
    
    def test_bulk_enhance_request_defaults(self):
        """Test BulkEnhanceRequest with defaults."""
        request = BulkEnhanceRequest(resume_ids=["id1"])
        
        assert request.enhancement_options == {}


class TestAIRouterDependencies:
    """Test dependency injection functions."""
    
    @patch('src.api.v1.ai.ai_router.get_settings')
    @patch('src.api.v1.ai.ai_router.create_ai_service')
    @pytest.mark.asyncio
    async def test_get_ai_service(self, mock_create_ai_service, mock_get_settings):
        """Test get_ai_service dependency."""
        # Setup
        mock_settings = MagicMock()
        mock_ai_service = MagicMock(spec=AIService)
        mock_get_settings.return_value = mock_settings
        mock_create_ai_service.return_value = mock_ai_service
        
        # Execute
        result = await get_ai_service()
        
        # Assertions
        assert result == mock_ai_service
        mock_get_settings.assert_called_once()
        mock_create_ai_service.assert_called_once_with(mock_settings)
    
    @pytest.mark.asyncio
    async def test_get_enhancement_service(self):
        """Test get_enhancement_service dependency."""
        # Setup
        mock_ai_service = MagicMock(spec=AIService)
        mock_session = MagicMock()
        
        with patch('src.api.v1.ai.ai_router.SqlAlchemyResumeRepository') as mock_repo_class:
            mock_repo = MagicMock()
            mock_repo_class.return_value = mock_repo
            
            # Execute
            result = await get_enhancement_service(mock_ai_service, mock_session)
            
            # Assertions
            assert isinstance(result, ResumeEnhancementService)
            mock_repo_class.assert_called_once_with(mock_session)


class TestAIRouterEndpoints:
    """Test AI router endpoints."""
    
    @pytest.fixture
    def mock_enhancement_service(self):
        """Create a mock enhancement service."""
        service = MagicMock(spec=ResumeEnhancementService)
        service.enhance_resume = AsyncMock()
        service.optimize_for_job = AsyncMock()
        service.generate_professional_summary = AsyncMock()
        service.bulk_enhance_resumes = AsyncMock()
        return service
    
    @pytest.mark.asyncio
    async def test_enhance_resume_success(self, mock_enhancement_service):
        """Test successful resume enhancement endpoint."""
        # Setup
        enhanced_resume = MagicMock()
        enhanced_resume.id = uuid4()
        mock_enhancement_service.enhance_resume.return_value = enhanced_resume
        
        request = EnhanceResumeRequest(
            resume_id="test-id",
            job_description="Software Engineer",
            tone="professional"
        )
        
        # Import endpoint function
        from src.api.v1.ai.ai_router import enhance_resume
        
        # Execute
        with patch('src.api.v1.ai.ai_router.EnhanceResumeCommand') as mock_command_class:
            mock_command = MagicMock()
            mock_command_class.return_value = mock_command
            
            result = await enhance_resume(request, mock_enhancement_service)
            
            # Assertions
            assert result["success"] is True
            assert result["enhanced_resume_id"] == enhanced_resume.id
            assert result["message"] == "Resume enhanced successfully"
            
            mock_command_class.assert_called_once_with(
                resume_id="test-id",
                job_description="Software Engineer",
                tone="professional"
            )
            mock_enhancement_service.enhance_resume.assert_called_once_with(mock_command)
    
    @pytest.mark.asyncio
    async def test_enhance_resume_not_found(self, mock_enhancement_service):
        """Test enhance resume endpoint with resume not found."""
        # Setup
        mock_enhancement_service.enhance_resume.side_effect = ValueError("Resume not found: test-id")
        
        request = EnhanceResumeRequest(resume_id="test-id")
        
        from src.api.v1.ai.ai_router import enhance_resume
        
        # Execute & Assert
        with pytest.raises(HTTPException) as exc_info:
            await enhance_resume(request, mock_enhancement_service)
        
        assert exc_info.value.status_code == 404
        assert "Resume not found: test-id" in str(exc_info.value.detail)
    
    @pytest.mark.asyncio
    async def test_enhance_resume_server_error(self, mock_enhancement_service):
        """Test enhance resume endpoint with server error."""
        # Setup
        mock_enhancement_service.enhance_resume.side_effect = Exception("AI service error")
        
        request = EnhanceResumeRequest(resume_id="test-id")
        
        from src.api.v1.ai.ai_router import enhance_resume
        
        # Execute & Assert
        with pytest.raises(HTTPException) as exc_info:
            await enhance_resume(request, mock_enhancement_service)
        
        assert exc_info.value.status_code == 500
        assert "Enhancement failed: AI service error" in str(exc_info.value.detail)
    
    @pytest.mark.asyncio
    async def test_optimize_resume_success(self, mock_enhancement_service):
        """Test successful resume optimization endpoint."""
        # Setup
        optimization_result = {
            "match_score": 85,
            "optimized_content": "Optimized content",
            "optimized_resume_id": uuid4()
        }
        mock_enhancement_service.optimize_for_job.return_value = optimization_result
        
        request = OptimizeResumeRequest(
            resume_id="test-id",
            job_description="Python Developer",
            create_optimized_version=True
        )
        
        from src.api.v1.ai.ai_router import optimize_resume
        
        # Execute
        with patch('src.api.v1.ai.ai_router.OptimizeResumeCommand') as mock_command_class:
            mock_command = MagicMock()
            mock_command_class.return_value = mock_command
            
            result = await optimize_resume(request, mock_enhancement_service)
            
            # Assertions
            assert result["success"] is True
            assert result["optimization_result"] == optimization_result
            
            mock_command_class.assert_called_once_with(
                resume_id="test-id",
                job_description="Python Developer",
                create_optimized_version=True
            )
            mock_enhancement_service.optimize_for_job.assert_called_once_with(mock_command)
    
    @pytest.mark.asyncio
    async def test_optimize_resume_not_found(self, mock_enhancement_service):
        """Test optimize resume endpoint with resume not found."""
        # Setup
        mock_enhancement_service.optimize_for_job.side_effect = ValueError("Resume not found")
        
        request = OptimizeResumeRequest(
            resume_id="nonexistent",
            job_description="Job desc"
        )
        
        from src.api.v1.ai.ai_router import optimize_resume
        
        # Execute & Assert
        with pytest.raises(HTTPException) as exc_info:
            await optimize_resume(request, mock_enhancement_service)
        
        assert exc_info.value.status_code == 404
    
    @pytest.mark.asyncio
    async def test_generate_professional_summary_success(self, mock_enhancement_service):
        """Test successful professional summary generation."""
        # Setup
        profile_data = {"name": "John Doe", "experience": []}
        mock_enhancement_service.generate_professional_summary.return_value = "Professional summary text"
        
        request = GenerateSummaryRequest(profile_data=profile_data)
        
        from src.api.v1.ai.ai_router import generate_professional_summary
        
        # Execute
        result = await generate_professional_summary(request, mock_enhancement_service)
        
        # Assertions
        assert result["success"] is True
        assert result["professional_summary"] == "Professional summary text"
        mock_enhancement_service.generate_professional_summary.assert_called_once_with(profile_data)
    
    @pytest.mark.asyncio
    async def test_generate_professional_summary_error(self, mock_enhancement_service):
        """Test professional summary generation with error."""
        # Setup
        mock_enhancement_service.generate_professional_summary.side_effect = Exception("AI error")
        
        request = GenerateSummaryRequest(profile_data={})
        
        from src.api.v1.ai.ai_router import generate_professional_summary
        
        # Execute & Assert
        with pytest.raises(HTTPException) as exc_info:
            await generate_professional_summary(request, mock_enhancement_service)
        
        assert exc_info.value.status_code == 500
        assert "Summary generation failed: AI error" in str(exc_info.value.detail)
    
    @pytest.mark.asyncio
    async def test_bulk_enhance_resumes_success(self, mock_enhancement_service):
        """Test successful bulk resume enhancement."""
        # Setup
        results = [
            {"resume_id": "id1", "enhanced_resume_id": uuid4(), "status": "success"},
            {"resume_id": "id2", "enhanced_resume_id": uuid4(), "status": "success"},
            {"resume_id": "id3", "status": "error", "error": "Not found"}
        ]
        mock_enhancement_service.bulk_enhance_resumes.return_value = results
        
        request = BulkEnhanceRequest(
            resume_ids=["id1", "id2", "id3"],
            enhancement_options={"tone": "casual"}
        )
        
        from src.api.v1.ai.ai_router import bulk_enhance_resumes
        
        # Execute
        result = await bulk_enhance_resumes(request, mock_enhancement_service)
        
        # Assertions
        assert result["success"] is True
        assert result["total_processed"] == 3
        assert result["successful"] == 2
        assert result["failed"] == 1
        assert result["results"] == results
        
        mock_enhancement_service.bulk_enhance_resumes.assert_called_once_with(
            resume_ids=["id1", "id2", "id3"],
            enhancement_options={"tone": "casual"}
        )
    
    @pytest.mark.asyncio
    async def test_bulk_enhance_resumes_error(self, mock_enhancement_service):
        """Test bulk enhancement with service error."""
        # Setup
        mock_enhancement_service.bulk_enhance_resumes.side_effect = Exception("Service error")
        
        request = BulkEnhanceRequest(resume_ids=["id1"])
        
        from src.api.v1.ai.ai_router import bulk_enhance_resumes
        
        # Execute & Assert
        with pytest.raises(HTTPException) as exc_info:
            await bulk_enhance_resumes(request, mock_enhancement_service)
        
        assert exc_info.value.status_code == 500
        assert "Bulk enhancement failed: Service error" in str(exc_info.value.detail)
    
    @pytest.mark.asyncio
    async def test_ai_health_check_healthy(self):
        """Test AI health check endpoint when healthy."""
        # Setup
        mock_ai_service = MagicMock(spec=AIService)
        mock_ai_service.generate_summary = AsyncMock(return_value="Test summary")
        
        # Create a mock settings object
        mock_settings = MagicMock()
        mock_settings.llm_provider = "openai"
        mock_ai_service.settings = mock_settings
        
        from src.api.v1.ai.ai_router import ai_health_check
        
        # Execute
        result = await ai_health_check(mock_ai_service)
        
        # Assertions
        assert result["status"] == "healthy"
        assert result["provider"] == "openai"
        assert result["test_successful"] is True
        
        # Check that test call was made with proper structure
        test_call_args = mock_ai_service.generate_summary.call_args[0][0]
        assert "personal_info" in test_call_args
        assert "work_experience" in test_call_args
        assert "skills" in test_call_args
        assert "education" in test_call_args
    
    @pytest.mark.asyncio
    async def test_ai_health_check_unhealthy(self):
        """Test AI health check endpoint when unhealthy."""
        # Setup
        mock_ai_service = MagicMock(spec=AIService)
        mock_ai_service.generate_summary = AsyncMock(side_effect=Exception("AI service down"))
        
        from src.api.v1.ai.ai_router import ai_health_check
        
        # Execute
        result = await ai_health_check(mock_ai_service)
        
        # Assertions
        assert result["status"] == "unhealthy"
        assert result["error"] == "AI service down"