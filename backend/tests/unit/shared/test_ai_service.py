"""
Unit tests for AI service abstract base class and implementations.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from typing import Dict, Any

from src.shared.infrastructure.ai_service import (
    AIService,
    LangChainAIService,
    LLMProvider,
    create_ai_service
)
from src.config.settings import Settings


class TestAIService:
    """Test the abstract AIService base class."""
    
    def test_ai_service_is_abstract(self):
        """Test that AIService cannot be instantiated directly."""
        with pytest.raises(TypeError):
            AIService()
    
    def test_ai_service_abstract_methods(self):
        """Test that AIService has the expected abstract methods."""
        abstract_methods = AIService.__abstractmethods__
        expected_methods = {
            "enhance_resume_content",
            "generate_summary", 
            "optimize_job_matching"
        }
        assert abstract_methods == expected_methods


class TestLLMProvider:
    """Test the LLMProvider enum."""
    
    def test_llm_provider_values(self):
        """Test that LLMProvider has the expected values."""
        assert LLMProvider.OPENAI == "openai"
        assert LLMProvider.ANTHROPIC == "anthropic"
    
    def test_llm_provider_string_conversion(self):
        """Test that LLMProvider can be created from strings."""
        assert LLMProvider("openai") == LLMProvider.OPENAI
        assert LLMProvider("anthropic") == LLMProvider.ANTHROPIC
    
    def test_llm_provider_invalid_value(self):
        """Test that invalid LLMProvider value raises error."""
        with pytest.raises(ValueError):
            LLMProvider("invalid_provider")


class TestLangChainAIService:
    """Test the LangChain AI service implementation."""
    
    @pytest.fixture
    def openai_settings(self):
        """Create settings for OpenAI provider."""
        return Settings(
            llm_provider="openai",
            openai_api_key="test-openai-key",
            openai_model="gpt-4o-mini",
            temperature=0.1,
            max_tokens=4000,
            database_url="sqlite:///:memory:",
            secret_key="test-secret"
        )
    
    @pytest.fixture
    def anthropic_settings(self):
        """Create settings for Anthropic provider."""
        return Settings(
            llm_provider="anthropic", 
            anthropic_api_key="test-anthropic-key",
            anthropic_model="claude-3-5-sonnet-20241022",
            temperature=0.1,
            max_tokens=4000,
            database_url="sqlite:///:memory:",
            secret_key="test-secret"
        )
    
    @patch('src.shared.infrastructure.ai_service.ChatOpenAI')
    def test_create_llm_openai(self, mock_chat_openai, openai_settings):
        """Test creating LLM with OpenAI provider."""
        service = LangChainAIService(openai_settings)
        
        mock_chat_openai.assert_called_once_with(
            api_key="test-openai-key",
            model="gpt-4o-mini",
            temperature=0.1,
            max_tokens=4000
        )
    
    @patch('src.shared.infrastructure.ai_service.ChatAnthropic')
    def test_create_llm_anthropic(self, mock_chat_anthropic, anthropic_settings):
        """Test creating LLM with Anthropic provider."""
        service = LangChainAIService(anthropic_settings)
        
        mock_chat_anthropic.assert_called_once_with(
            api_key="test-anthropic-key",
            model="claude-3-5-sonnet-20241022",
            temperature=0.1,
            max_tokens=4000
        )
    
    def test_create_llm_missing_openai_key(self):
        """Test creating LLM with missing OpenAI API key."""
        settings = Settings(
            llm_provider="openai",
            openai_api_key=None,
            database_url="sqlite:///:memory:",
            secret_key="test-secret"
        )
        
        with pytest.raises(ValueError, match="OpenAI API key not configured"):
            LangChainAIService(settings)
    
    def test_create_llm_missing_anthropic_key(self):
        """Test creating LLM with missing Anthropic API key."""
        settings = Settings(
            llm_provider="anthropic",
            anthropic_api_key=None,
            database_url="sqlite:///:memory:",
            secret_key="test-secret"
        )
        
        with pytest.raises(ValueError, match="Anthropic API key not configured"):
            LangChainAIService(settings)
    
    def test_create_llm_unsupported_provider(self):
        """Test creating LLM with unsupported provider."""
        settings = Settings(
            llm_provider="unsupported",
            database_url="sqlite:///:memory:",
            secret_key="test-secret"
        )
        
        with pytest.raises(ValueError, match="is not a valid LLMProvider"):
            LangChainAIService(settings)
    
    @patch('src.shared.infrastructure.ai_service.ChatOpenAI')
    @pytest.mark.asyncio
    async def test_enhance_resume_content_basic(self, mock_chat_openai, openai_settings):
        """Test basic resume content enhancement."""
        # Setup mock
        mock_llm = MagicMock()
        mock_chain = MagicMock()
        mock_chain.ainvoke = AsyncMock(return_value="Enhanced resume content")
        mock_llm.__or__ = MagicMock(return_value=mock_chain)
        mock_chat_openai.return_value = mock_llm
        
        service = LangChainAIService(openai_settings)
        
        # Test
        result = await service.enhance_resume_content(
            content="Basic resume content",
            job_description="Software Engineer position",
            tone="professional"
        )
        
        # Assertions
        assert result == "Enhanced resume content"
        mock_chain.ainvoke.assert_called_once()
        
        # Check that the call included proper messages
        call_args = mock_chain.ainvoke.call_args[0][0]
        assert len(call_args) == 2  # SystemMessage and HumanMessage
        assert "professional" in call_args[0].content
        assert "Software Engineer position" in call_args[0].content
        assert "Basic resume content" in call_args[1].content
    
    @patch('src.shared.infrastructure.ai_service.ChatOpenAI')
    @pytest.mark.asyncio
    async def test_enhance_resume_content_without_job_description(self, mock_chat_openai, openai_settings):
        """Test resume enhancement without job description."""
        # Setup mock
        mock_llm = MagicMock()
        mock_chain = MagicMock()
        mock_chain.ainvoke = AsyncMock(return_value="Enhanced content")
        mock_llm.__or__ = MagicMock(return_value=mock_chain)
        mock_chat_openai.return_value = mock_llm
        
        service = LangChainAIService(openai_settings)
        
        result = await service.enhance_resume_content(
            content="Basic content"
        )
        
        assert result == "Enhanced content"
        
        # Check that job description context is not included
        call_args = mock_chain.ainvoke.call_args[0][0]
        assert "Job Description Context:" not in call_args[0].content
    
    @patch('src.shared.infrastructure.ai_service.ChatOpenAI')
    @pytest.mark.asyncio
    async def test_generate_summary(self, mock_chat_openai, openai_settings):
        """Test professional summary generation."""
        # Setup mock
        mock_llm = MagicMock()
        mock_chain = MagicMock()
        mock_chain.ainvoke = AsyncMock(return_value="Professional summary")
        mock_llm.__or__ = MagicMock(return_value=mock_chain)
        mock_chat_openai.return_value = mock_llm
        
        service = LangChainAIService(openai_settings)
        
        profile_data = {
            "personal_info": {
                "full_name": "John Doe",
                "email": "john@example.com",
                "summary": "Experienced developer"
            },
            "work_experience": [
                {
                    "position": "Senior Developer", 
                    "company": "Tech Corp"
                }
            ],
            "skills": [
                {"name": "Python"},
                {"name": "FastAPI"}
            ],
            "education": [
                {"degree": "Computer Science"}
            ]
        }
        
        result = await service.generate_summary(profile_data)
        
        assert result == "Professional summary"
        mock_chain.ainvoke.assert_called_once()
        
        # Check that profile data is properly formatted in the prompt
        call_args = mock_chain.ainvoke.call_args[0][0]
        human_message_content = call_args[1].content
        assert "John Doe" in human_message_content
        assert "Senior Developer" in human_message_content
        assert "Python" in human_message_content
    
    @patch('src.shared.infrastructure.ai_service.ChatOpenAI')
    @pytest.mark.asyncio
    async def test_optimize_job_matching_valid_json(self, mock_chat_openai, openai_settings):
        """Test job matching optimization with valid JSON response."""
        # Setup mock
        mock_llm = MagicMock()
        mock_chain = MagicMock()
        
        json_response = """{
            "match_score": 85,
            "optimized_content": "Optimized resume content",
            "missing_keywords": ["Docker", "AWS"],
            "recommended_additions": ["Cloud experience"],
            "ats_compatibility": "high",
            "improvement_suggestions": ["Add quantified achievements"]
        }"""
        
        mock_chain.ainvoke = AsyncMock(return_value=json_response)
        mock_llm.__or__ = MagicMock(return_value=mock_chain)
        mock_chat_openai.return_value = mock_llm
        
        service = LangChainAIService(openai_settings)
        
        result = await service.optimize_job_matching(
            resume_content="Resume content",
            job_description="Job description"
        )
        
        assert result["match_score"] == 85
        assert result["optimized_content"] == "Optimized resume content"
        assert result["missing_keywords"] == ["Docker", "AWS"]
        assert result["ats_compatibility"] == "high"
    
    @patch('src.shared.infrastructure.ai_service.ChatOpenAI')
    @pytest.mark.asyncio
    async def test_optimize_job_matching_invalid_json(self, mock_chat_openai, openai_settings):
        """Test job matching optimization with invalid JSON response."""
        # Setup mock
        mock_llm = MagicMock()
        mock_chain = MagicMock()
        mock_chain.ainvoke = AsyncMock(return_value="Invalid JSON response")
        mock_llm.__or__ = MagicMock(return_value=mock_chain)
        mock_chat_openai.return_value = mock_llm
        
        service = LangChainAIService(openai_settings)
        
        result = await service.optimize_job_matching(
            resume_content="Resume content",
            job_description="Job description"
        )
        
        # Should return fallback response
        assert result["match_score"] == 75
        assert result["optimized_content"] == "Invalid JSON response"
        assert result["missing_keywords"] == []
        assert result["ats_compatibility"] == "medium"
        assert "Review and optimize content manually" in result["improvement_suggestions"]


class TestCreateAIService:
    """Test the AI service factory function."""
    
    def test_create_ai_service_openai(self):
        """Test creating AI service with OpenAI settings."""
        settings = Settings(
            llm_provider="openai",
            openai_api_key="test-key",
            database_url="sqlite:///:memory:",
            secret_key="test-secret"
        )
        
        with patch('src.shared.infrastructure.ai_service.ChatOpenAI'):
            service = create_ai_service(settings)
            
            assert isinstance(service, LangChainAIService)
            assert service.settings == settings
    
    def test_create_ai_service_anthropic(self):
        """Test creating AI service with Anthropic settings."""
        settings = Settings(
            llm_provider="anthropic",
            anthropic_api_key="test-key",
            database_url="sqlite:///:memory:",
            secret_key="test-secret"
        )
        
        with patch('src.shared.infrastructure.ai_service.ChatAnthropic'):
            service = create_ai_service(settings)
            
            assert isinstance(service, LangChainAIService)
            assert service.settings == settings