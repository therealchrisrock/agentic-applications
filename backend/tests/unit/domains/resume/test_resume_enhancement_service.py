"""
Unit tests for Resume Enhancement Service.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4
from typing import Dict, Any

from src.domains.resume.application.services.resume_enhancement_service import ResumeEnhancementService
from src.domains.resume.application.commands.enhance_resume_command import EnhanceResumeCommand
from src.domains.resume.application.commands.optimize_resume_command import OptimizeResumeCommand
from src.domains.resume.domain.resume_aggregate import Resume, ResumeStatus, ResumeContent, ResumeMetadata
from src.shared.infrastructure.ai_service import AIService


class TestResumeEnhancementService:
    """Test the Resume Enhancement Service."""
    
    @pytest.fixture
    def mock_ai_service(self):
        """Create a mock AI service."""
        mock_service = MagicMock(spec=AIService)
        mock_service.enhance_resume_content = AsyncMock()
        mock_service.optimize_job_matching = AsyncMock()
        mock_service.generate_summary = AsyncMock()
        return mock_service
    
    @pytest.fixture
    def mock_resume_repository(self):
        """Create a mock resume repository."""
        mock_repo = MagicMock()
        mock_repo.get_by_id = AsyncMock()
        mock_repo.save = AsyncMock()
        return mock_repo
    
    @pytest.fixture
    def service(self, mock_ai_service, mock_resume_repository):
        """Create resume enhancement service with mocks."""
        return ResumeEnhancementService(mock_ai_service, mock_resume_repository)
    
    @pytest.fixture
    def sample_resume(self):
        """Create a sample resume for testing."""
        resume_id = uuid4()
        user_id = uuid4()
        template_id = uuid4()
        
        metadata = ResumeMetadata(
            job_title="Software Engineer",
            company="Tech Corp",
            target_industry="Technology",
            experience_level="Senior"
        )
        
        content = ResumeContent(
            structured_data={
                "personal_info": {"name": "John Doe"},
                "experience": [{"title": "Developer", "company": "StartupCo"}]
            },
            rendered_blocks=[{"type": "header", "content": "John Doe"}],
            generated_html="<div>John Doe Resume</div>"
        )
        
        return Resume(
            id=str(resume_id),
            user_id=str(user_id),
            profile_id=str(uuid4()),
            template_id=str(template_id),
            title="Software Engineer Resume",
            content=content,
            status=ResumeStatus.COMPLETED,
            metadata=metadata
        )
    
    @pytest.mark.asyncio
    async def test_enhance_resume_success(self, service, mock_ai_service, mock_resume_repository, sample_resume):
        """Test successful resume enhancement."""
        # Setup
        resume_id = str(sample_resume.id)
        command = EnhanceResumeCommand(
            resume_id=resume_id,
            job_description="Python developer position",
            tone="professional"
        )
        
        mock_resume_repository.get_by_id.return_value = sample_resume
        mock_ai_service.enhance_resume_content.return_value = "Enhanced resume content"
        
        # Mock the create_enhanced_version method
        enhanced_resume = MagicMock()
        enhanced_resume.id = uuid4()
        with patch.object(sample_resume, 'create_enhanced_version', return_value=enhanced_resume):
            # Execute
            result = await service.enhance_resume(command)
            
            # Assertions
            assert result == enhanced_resume
            mock_resume_repository.get_by_id.assert_called_once_with(command.resume_id)
            mock_ai_service.enhance_resume_content.assert_called_once()
            mock_resume_repository.save.assert_called_once_with(enhanced_resume)
            
            # Check AI service was called with correct parameters
            ai_call_args = mock_ai_service.enhance_resume_content.call_args
            assert ai_call_args[1]['job_description'] == "Python developer position"
            assert ai_call_args[1]['tone'] == "professional"
    
    @pytest.mark.asyncio
    async def test_enhance_resume_not_found(self, service, mock_resume_repository):
        """Test resume enhancement when resume not found."""
        # Setup
        command = EnhanceResumeCommand(
            resume_id="nonexistent-id",
            job_description="Some job",
            tone="professional"
        )
        
        mock_resume_repository.get_by_id.return_value = None
        
        # Execute & Assert
        with pytest.raises(ValueError, match="Resume not found: nonexistent-id"):
            await service.enhance_resume(command)
    
    @pytest.mark.asyncio
    async def test_enhance_resume_with_default_tone(self, service, mock_ai_service, mock_resume_repository, sample_resume):
        """Test resume enhancement with default tone."""
        # Setup
        command = EnhanceResumeCommand(
            resume_id=str(sample_resume.id),
            job_description="Developer role"
        )  # No tone specified
        
        mock_resume_repository.get_by_id.return_value = sample_resume
        mock_ai_service.enhance_resume_content.return_value = "Enhanced content"
        
        enhanced_resume = MagicMock()
        with patch.object(sample_resume, 'create_enhanced_version', return_value=enhanced_resume):
            # Execute
            await service.enhance_resume(command)
            
            # Check that default tone was used
            ai_call_args = mock_ai_service.enhance_resume_content.call_args
            assert ai_call_args[1]['tone'] == "professional"
    
    @pytest.mark.asyncio
    async def test_optimize_for_job_success(self, service, mock_ai_service, mock_resume_repository, sample_resume):
        """Test successful job optimization."""
        # Setup
        command = OptimizeResumeCommand(
            resume_id=str(sample_resume.id),
            job_description="Senior Python Developer position",
            create_optimized_version=True
        )
        
        optimization_result = {
            "match_score": 85,
            "optimized_content": "Optimized resume content",
            "missing_keywords": ["Docker", "AWS"],
            "recommended_additions": ["Cloud experience"],
            "ats_compatibility": "high",
            "improvement_suggestions": ["Add metrics"]
        }
        
        mock_resume_repository.get_by_id.return_value = sample_resume
        mock_ai_service.optimize_job_matching.return_value = optimization_result.copy()
        
        optimized_resume = MagicMock()
        optimized_resume.id = uuid4()
        
        with patch.object(sample_resume, 'create_enhanced_version', return_value=optimized_resume):
            # Execute
            result = await service.optimize_for_job(command)
            
            # Assertions
            assert result["match_score"] == 85
            assert result["optimized_content"] == "Optimized resume content"
            assert result["optimized_resume_id"] == optimized_resume.id
            
            mock_resume_repository.get_by_id.assert_called_once_with(command.resume_id)
            mock_ai_service.optimize_job_matching.assert_called_once()
            mock_resume_repository.save.assert_called_once_with(optimized_resume)
    
    @pytest.mark.asyncio
    async def test_optimize_for_job_without_creating_version(self, service, mock_ai_service, mock_resume_repository, sample_resume):
        """Test job optimization without creating optimized version."""
        # Setup
        command = OptimizeResumeCommand(
            resume_id=str(sample_resume.id),
            job_description="Developer position",
            create_optimized_version=False
        )
        
        optimization_result = {
            "match_score": 75,
            "optimized_content": "Optimized content",
            "missing_keywords": ["Python"],
            "recommended_additions": ["FastAPI"],
            "ats_compatibility": "medium",
            "improvement_suggestions": ["Improve keywords"]
        }
        
        mock_resume_repository.get_by_id.return_value = sample_resume
        mock_ai_service.optimize_job_matching.return_value = optimization_result.copy()
        
        # Execute
        result = await service.optimize_for_job(command)
        
        # Assertions
        assert result["match_score"] == 75
        assert "optimized_resume_id" not in result
        
        # Should not save any new resume
        mock_resume_repository.save.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_optimize_for_job_not_found(self, service, mock_resume_repository):
        """Test job optimization when resume not found."""
        # Setup
        command = OptimizeResumeCommand(
            resume_id="nonexistent-id",
            job_description="Some job",
            create_optimized_version=False
        )
        
        mock_resume_repository.get_by_id.return_value = None
        
        # Execute & Assert
        with pytest.raises(ValueError, match="Resume not found: nonexistent-id"):
            await service.optimize_for_job(command)
    
    @pytest.mark.asyncio
    async def test_generate_professional_summary(self, service, mock_ai_service):
        """Test professional summary generation."""
        # Setup
        profile_data = {
            "personal_info": {"full_name": "Jane Doe"},
            "work_experience": [{"title": "Developer", "company": "TechCo"}],
            "skills": [{"name": "Python"}, {"name": "FastAPI"}],
            "education": [{"degree": "Computer Science"}]
        }
        
        mock_ai_service.generate_summary.return_value = "Professional summary text"
        
        # Execute
        result = await service.generate_professional_summary(profile_data)
        
        # Assertions
        assert result == "Professional summary text"
        mock_ai_service.generate_summary.assert_called_once_with(profile_data)
    
    @pytest.mark.asyncio
    async def test_bulk_enhance_resumes_all_success(self, service, mock_ai_service, mock_resume_repository):
        """Test bulk resume enhancement with all successes."""
        # Setup
        resume_ids = [str(uuid4()) for _ in range(3)]
        enhancement_options = {
            "job_description": "Software Engineer",
            "tone": "professional"
        }
        
        # Mock resumes
        resumes = []
        enhanced_resumes = []
        for resume_id in resume_ids:
            resume = MagicMock()
            resume.id = resume_id
            enhanced_resume = MagicMock()
            enhanced_resume.id = uuid4()
            
            resumes.append(resume)
            enhanced_resumes.append(enhanced_resume)
        
        mock_resume_repository.get_by_id.side_effect = resumes
        mock_ai_service.enhance_resume_content.return_value = "Enhanced content"
        
        # Mock create_enhanced_version for each resume
        for i, resume in enumerate(resumes):
            resume.create_enhanced_version.return_value = enhanced_resumes[i]
        
        # Execute
        results = await service.bulk_enhance_resumes(resume_ids, enhancement_options)
        
        # Assertions
        assert len(results) == 3
        for i, result in enumerate(results):
            assert result["resume_id"] == resume_ids[i]
            assert result["enhanced_resume_id"] == enhanced_resumes[i].id
            assert result["status"] == "success"
        
        # Check all resumes were processed
        assert mock_resume_repository.get_by_id.call_count == 3
        assert mock_resume_repository.save.call_count == 3
    
    @pytest.mark.asyncio
    async def test_bulk_enhance_resumes_with_failures(self, service, mock_ai_service, mock_resume_repository):
        """Test bulk resume enhancement with some failures."""
        # Setup
        resume_ids = [str(uuid4()) for _ in range(3)]
        enhancement_options = {"job_description": "Developer"}
        
        # First resume succeeds, second fails, third succeeds
        resumes = [MagicMock(), None, MagicMock()]  # Second is None (not found)
        enhanced_resumes = [MagicMock(), None, MagicMock()]
        
        mock_resume_repository.get_by_id.side_effect = resumes
        mock_ai_service.enhance_resume_content.return_value = "Enhanced content"
        
        # Configure successful resumes
        for i, resume in enumerate(resumes):
            if resume:
                resume.create_enhanced_version.return_value = enhanced_resumes[i]
                enhanced_resumes[i].id = uuid4()
        
        # Execute
        results = await service.bulk_enhance_resumes(resume_ids, enhancement_options)
        
        # Assertions
        assert len(results) == 3
        
        # Check first result (success)
        assert results[0]["status"] == "success"
        assert "enhanced_resume_id" in results[0]
        
        # Check second result (failure)
        assert results[1]["status"] == "error"
        assert "error" in results[1]
        assert "Resume not found" in results[1]["error"]
        
        # Check third result (success)
        assert results[2]["status"] == "success"
        assert "enhanced_resume_id" in results[2]
    
    @pytest.mark.asyncio
    async def test_bulk_enhance_resumes_empty_list(self, service):
        """Test bulk enhancement with empty resume list."""
        # Execute
        results = await service.bulk_enhance_resumes([], {})
        
        # Assertions
        assert results == []
    
    def test_extract_resume_content_basic_info(self, service, sample_resume):
        """Test extracting resume content with basic information."""
        # Execute
        content = service._extract_resume_content(sample_resume)
        
        # Assertions
        assert "Resume Title: Software Engineer Resume" in content
        assert f"User ID: {sample_resume.user_id}" in content
        assert f"Template ID: {sample_resume.template_id}" in content
        assert f"Status: {sample_resume.status.value}" in content
    
    def test_extract_resume_content_with_metadata(self, service, sample_resume):
        """Test extracting resume content with metadata."""
        # Execute
        content = service._extract_resume_content(sample_resume)
        
        # Assertions
        assert "Target Job: Software Engineer" in content
        assert "Target Company: Tech Corp" in content
        assert "Target Industry: Technology" in content
        assert "Experience Level: Senior" in content
    
    def test_extract_resume_content_with_structured_data(self, service, sample_resume):
        """Test extracting resume content with structured data."""
        # Execute
        content = service._extract_resume_content(sample_resume)
        
        # Assertions
        assert "Structured Content:" in content
        assert "John Doe" in content
        assert "Developer" in content
    
    def test_extract_resume_content_with_rendered_blocks(self, service, sample_resume):
        """Test extracting resume content with rendered blocks."""
        # Execute
        content = service._extract_resume_content(sample_resume)
        
        # Assertions
        assert "Rendered Blocks:" in content
        assert "Block 1:" in content
        assert "header" in content
    
    def test_extract_resume_content_with_html(self, service, sample_resume):
        """Test extracting resume content with generated HTML."""
        # Execute
        content = service._extract_resume_content(sample_resume)
        
        # Assertions
        assert "Generated HTML:" in content
        assert "<div>John Doe Resume</div>" in content
    
    def test_extract_resume_content_minimal_resume(self, service):
        """Test extracting content from minimal resume."""
        # Setup minimal resume
        minimal_content = ResumeContent()
        minimal_resume = Resume(
            id=str(uuid4()),
            user_id=str(uuid4()),
            profile_id=str(uuid4()),
            template_id=str(uuid4()),
            title="Basic Resume",
            content=minimal_content,
            status=ResumeStatus.DRAFT
        )
        
        # Execute
        content = service._extract_resume_content(minimal_resume)
        
        # Assertions
        assert "Resume Title: Basic Resume" in content
        assert "Status: draft" in content
        # Should not contain metadata sections since they're None
        assert "Target Job:" not in content
        assert "Structured Content:" not in content