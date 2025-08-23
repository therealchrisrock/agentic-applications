"""
Integration tests for AI endpoints.
"""

import pytest
from uuid import uuid4
from unittest.mock import AsyncMock, MagicMock, patch
from httpx import AsyncClient

from src.domains.resume.domain.resume_aggregate import Resume, ResumeStatus


class TestAIEndpointsIntegration:
    """Integration tests for AI endpoints with full request/response cycle."""
    
    @pytest.fixture
    async def mock_dependencies(self):
        """Mock all AI service dependencies for integration tests."""
        with patch('src.api.v1.ai.ai_router.get_ai_service') as mock_get_ai_service, \
             patch('src.api.v1.ai.ai_router.get_enhancement_service') as mock_get_enhancement_service:
            
            # Create mock AI service
            mock_ai_service = MagicMock()
            mock_get_ai_service.return_value = mock_ai_service
            
            # Create mock enhancement service
            mock_enhancement_service = MagicMock()
            mock_enhancement_service.enhance_resume = AsyncMock()
            mock_enhancement_service.optimize_for_job = AsyncMock()
            mock_enhancement_service.generate_professional_summary = AsyncMock()
            mock_enhancement_service.bulk_enhance_resumes = AsyncMock()
            mock_get_enhancement_service.return_value = mock_enhancement_service
            
            yield {
                'ai_service': mock_ai_service,
                'enhancement_service': mock_enhancement_service
            }
    
    @pytest.mark.asyncio
    async def test_enhance_resume_endpoint_integration(self, async_client: AsyncClient, mock_dependencies):
        """Test enhance resume endpoint integration."""
        # Setup
        enhanced_resume = MagicMock()
        enhanced_resume.id = uuid4()
        mock_dependencies['enhancement_service'].enhance_resume.return_value = enhanced_resume
        
        request_data = {
            "resume_id": str(uuid4()),
            "job_description": "Senior Python Developer at tech company",
            "tone": "professional"
        }
        
        # Execute
        response = await async_client.post("/v1/ai/enhance-resume", json=request_data)
        
        # Assertions
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["success"] is True
        assert response_data["enhanced_resume_id"] == str(enhanced_resume.id)
        assert response_data["message"] == "Resume enhanced successfully"
        
        # Verify service was called
        mock_dependencies['enhancement_service'].enhance_resume.assert_called_once()
        call_args = mock_dependencies['enhancement_service'].enhance_resume.call_args[0][0]
        assert call_args.resume_id == request_data["resume_id"]
        assert call_args.job_description == request_data["job_description"]
        assert call_args.tone == request_data["tone"]
    
    @pytest.mark.asyncio
    async def test_enhance_resume_endpoint_not_found(self, async_client: AsyncClient, mock_dependencies):
        """Test enhance resume endpoint with resume not found."""
        # Setup
        mock_dependencies['enhancement_service'].enhance_resume.side_effect = ValueError("Resume not found: test-id")
        
        request_data = {
            "resume_id": "test-id",
            "job_description": "Software Engineer"
        }
        
        # Execute
        response = await async_client.post("/v1/ai/enhance-resume", json=request_data)
        
        # Assertions
        assert response.status_code == 404
        response_data = response.json()
        assert "Resume not found: test-id" in response_data["detail"]
    
    @pytest.mark.asyncio
    async def test_enhance_resume_endpoint_server_error(self, async_client: AsyncClient, mock_dependencies):
        """Test enhance resume endpoint with server error."""
        # Setup
        mock_dependencies['enhancement_service'].enhance_resume.side_effect = Exception("AI service unavailable")
        
        request_data = {
            "resume_id": str(uuid4())
        }
        
        # Execute
        response = await async_client.post("/v1/ai/enhance-resume", json=request_data)
        
        # Assertions
        assert response.status_code == 500
        response_data = response.json()
        assert "Enhancement failed: AI service unavailable" in response_data["detail"]
    
    @pytest.mark.asyncio
    async def test_optimize_resume_endpoint_integration(self, async_client: AsyncClient, mock_dependencies):
        """Test optimize resume endpoint integration."""
        # Setup
        optimization_result = {
            "match_score": 85,
            "optimized_content": "Optimized resume content with better keywords",
            "missing_keywords": ["Docker", "Kubernetes"],
            "recommended_additions": ["Cloud architecture experience"],
            "ats_compatibility": "high",
            "improvement_suggestions": ["Add quantified achievements", "Include technical leadership examples"],
            "optimized_resume_id": uuid4()
        }
        mock_dependencies['enhancement_service'].optimize_for_job.return_value = optimization_result
        
        request_data = {
            "resume_id": str(uuid4()),
            "job_description": "Senior DevOps Engineer with cloud expertise",
            "create_optimized_version": True
        }
        
        # Execute
        response = await async_client.post("/v1/ai/optimize-resume", json=request_data)
        
        # Assertions
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["success"] is True
        assert response_data["optimization_result"]["match_score"] == 85
        assert "Docker" in response_data["optimization_result"]["missing_keywords"]
        assert response_data["optimization_result"]["ats_compatibility"] == "high"
        
        # Verify service was called
        mock_dependencies['enhancement_service'].optimize_for_job.assert_called_once()
        call_args = mock_dependencies['enhancement_service'].optimize_for_job.call_args[0][0]
        assert call_args.create_optimized_version is True
    
    @pytest.mark.asyncio
    async def test_generate_summary_endpoint_integration(self, async_client: AsyncClient, mock_dependencies):
        """Test generate professional summary endpoint integration."""
        # Setup
        mock_dependencies['enhancement_service'].generate_professional_summary.return_value = (
            "Experienced software engineer with 8+ years developing scalable web applications. "
            "Proven expertise in Python, FastAPI, and cloud technologies with a track record "
            "of leading cross-functional teams and delivering high-impact solutions."
        )
        
        request_data = {
            "profile_data": {
                "personal_info": {
                    "full_name": "Jane Smith",
                    "email": "jane@example.com",
                    "summary": "Full stack developer"
                },
                "work_experience": [
                    {
                        "position": "Senior Software Engineer",
                        "company": "TechCorp",
                        "duration": "2020-2024",
                        "description": "Led development of microservices architecture"
                    }
                ],
                "skills": [
                    {"name": "Python", "level": "Expert"},
                    {"name": "FastAPI", "level": "Advanced"},
                    {"name": "AWS", "level": "Intermediate"}
                ],
                "education": [
                    {
                        "degree": "Bachelor of Computer Science",
                        "institution": "University of Technology",
                        "year": "2016"
                    }
                ]
            }
        }
        
        # Execute
        response = await async_client.post("/v1/ai/generate-summary", json=request_data)
        
        # Assertions
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["success"] is True
        summary = response_data["professional_summary"]
        assert "Experienced software engineer" in summary
        assert "8+ years" in summary
        assert "Python" in summary
        
        # Verify service was called with correct profile data
        mock_dependencies['enhancement_service'].generate_professional_summary.assert_called_once()
        call_args = mock_dependencies['enhancement_service'].generate_professional_summary.call_args[0][0]
        assert call_args["personal_info"]["full_name"] == "Jane Smith"
    
    @pytest.mark.asyncio
    async def test_bulk_enhance_endpoint_integration(self, async_client: AsyncClient, mock_dependencies):
        """Test bulk enhance resumes endpoint integration."""
        # Setup
        results = [
            {
                "resume_id": "resume-1",
                "enhanced_resume_id": uuid4(),
                "status": "success"
            },
            {
                "resume_id": "resume-2", 
                "enhanced_resume_id": uuid4(),
                "status": "success"
            },
            {
                "resume_id": "resume-3",
                "status": "error",
                "error": "Resume not found: resume-3"
            }
        ]
        mock_dependencies['enhancement_service'].bulk_enhance_resumes.return_value = results
        
        request_data = {
            "resume_ids": ["resume-1", "resume-2", "resume-3"],
            "enhancement_options": {
                "job_description": "Software Engineer position at startup",
                "tone": "enthusiastic"
            }
        }
        
        # Execute
        response = await async_client.post("/v1/ai/bulk-enhance", json=request_data)
        
        # Assertions
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["success"] is True
        assert response_data["total_processed"] == 3
        assert response_data["successful"] == 2
        assert response_data["failed"] == 1
        assert len(response_data["results"]) == 3
        
        # Check individual results
        success_results = [r for r in response_data["results"] if r["status"] == "success"]
        error_results = [r for r in response_data["results"] if r["status"] == "error"]
        assert len(success_results) == 2
        assert len(error_results) == 1
        assert error_results[0]["error"] == "Resume not found: resume-3"
        
        # Verify service was called with correct parameters
        mock_dependencies['enhancement_service'].bulk_enhance_resumes.assert_called_once_with(
            resume_ids=["resume-1", "resume-2", "resume-3"],
            enhancement_options={
                "job_description": "Software Engineer position at startup",
                "tone": "enthusiastic"
            }
        )
    
    @pytest.mark.asyncio
    async def test_ai_health_check_endpoint_healthy(self, async_client: AsyncClient, mock_dependencies):
        """Test AI health check endpoint when service is healthy."""
        # Setup
        mock_dependencies['ai_service'].generate_summary = AsyncMock(return_value="Test summary generated")
        mock_dependencies['ai_service'].settings.llm_provider = "openai"
        
        # Execute
        response = await async_client.get("/v1/ai/health")
        
        # Assertions
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["status"] == "healthy"
        assert response_data["provider"] == "openai"
        assert response_data["test_successful"] is True
        
        # Verify test call was made
        mock_dependencies['ai_service'].generate_summary.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_ai_health_check_endpoint_unhealthy(self, async_client: AsyncClient, mock_dependencies):
        """Test AI health check endpoint when service is unhealthy."""
        # Setup
        mock_dependencies['ai_service'].generate_summary = AsyncMock(
            side_effect=Exception("Connection timeout to AI service")
        )
        
        # Execute
        response = await async_client.get("/v1/ai/health")
        
        # Assertions
        assert response.status_code == 200  # Health check doesn't fail with HTTP error
        response_data = response.json()
        assert response_data["status"] == "unhealthy"
        assert response_data["error"] == "Connection timeout to AI service"
    
    @pytest.mark.asyncio
    async def test_enhance_resume_invalid_request_data(self, async_client: AsyncClient, mock_dependencies):
        """Test enhance resume endpoint with invalid request data."""
        # Missing required resume_id
        request_data = {
            "job_description": "Software Engineer"
            # resume_id is missing
        }
        
        # Execute
        response = await async_client.post("/v1/ai/enhance-resume", json=request_data)
        
        # Assertions
        assert response.status_code == 422  # Validation error
        response_data = response.json()
        assert "detail" in response_data
        # Should contain validation error details
        errors = response_data["detail"]
        assert any("resume_id" in str(error) for error in errors)
    
    @pytest.mark.asyncio
    async def test_optimize_resume_invalid_request_data(self, async_client: AsyncClient, mock_dependencies):
        """Test optimize resume endpoint with invalid request data."""
        # Missing required job_description
        request_data = {
            "resume_id": str(uuid4())
            # job_description is missing
        }
        
        # Execute
        response = await async_client.post("/v1/ai/optimize-resume", json=request_data)
        
        # Assertions
        assert response.status_code == 422
        response_data = response.json()
        errors = response_data["detail"]
        assert any("job_description" in str(error) for error in errors)
    
    @pytest.mark.asyncio
    async def test_bulk_enhance_empty_resume_ids(self, async_client: AsyncClient, mock_dependencies):
        """Test bulk enhance with empty resume IDs list."""
        # Setup
        mock_dependencies['enhancement_service'].bulk_enhance_resumes.return_value = []
        
        request_data = {
            "resume_ids": [],
            "enhancement_options": {"tone": "professional"}
        }
        
        # Execute
        response = await async_client.post("/v1/ai/bulk-enhance", json=request_data)
        
        # Assertions
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["success"] is True
        assert response_data["total_processed"] == 0
        assert response_data["successful"] == 0
        assert response_data["failed"] == 0
        assert response_data["results"] == []