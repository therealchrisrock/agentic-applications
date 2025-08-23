"""LangChain-based AI service for flexible LLM provider support."""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from enum import Enum

from langchain_core.language_models import BaseLanguageModel
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import StrOutputParser

from ...config.settings import Settings


class LLMProvider(str, Enum):
    """Supported LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"


class AIService(ABC):
    """Abstract base class for AI services."""
    
    @abstractmethod
    async def enhance_resume_content(
        self, 
        content: str, 
        job_description: Optional[str] = None,
        tone: str = "professional"
    ) -> str:
        """Enhance resume content using AI."""
        pass
    
    @abstractmethod
    async def generate_summary(
        self, 
        profile_data: Dict[str, Any]
    ) -> str:
        """Generate a professional summary from profile data."""
        pass
    
    @abstractmethod
    async def optimize_job_matching(
        self,
        resume_content: str,
        job_description: str
    ) -> Dict[str, Any]:
        """Optimize resume content for specific job matching."""
        pass


class LangChainAIService(AIService):
    """LangChain-based AI service with multiple provider support."""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.llm = self._create_llm()
        self.output_parser = StrOutputParser()
        
    def _create_llm(self) -> BaseLanguageModel:
        """Create LLM instance based on configured provider."""
        provider = LLMProvider(self.settings.llm_provider.lower())
        
        if provider == LLMProvider.OPENAI:
            if not self.settings.openai_api_key:
                raise ValueError("OpenAI API key not configured")
            return ChatOpenAI(
                api_key=self.settings.openai_api_key,
                model=self.settings.openai_model,
                temperature=self.settings.temperature,
                max_tokens=self.settings.max_tokens
            )
        elif provider == LLMProvider.ANTHROPIC:
            if not self.settings.anthropic_api_key:
                raise ValueError("Anthropic API key not configured")
            return ChatAnthropic(
                api_key=self.settings.anthropic_api_key,
                model=self.settings.anthropic_model,
                temperature=self.settings.temperature,
                max_tokens=self.settings.max_tokens
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
    
    async def enhance_resume_content(
        self, 
        content: str, 
        job_description: Optional[str] = None,
        tone: str = "professional"
    ) -> str:
        """Enhance resume content using AI."""
        system_prompt = f"""You are a professional resume writer with extensive experience in career development and ATS optimization.

Your task is to enhance the provided resume content while maintaining authenticity and accuracy.

Guidelines:
- Maintain a {tone} tone throughout
- Use strong action verbs and quantifiable achievements
- Optimize for ATS (Applicant Tracking Systems)
- Keep the original meaning and facts intact
- Improve clarity, impact, and readability
- Remove redundancy and improve flow

{"Job Description Context: " + job_description if job_description else ""}

Provide only the enhanced content without explanations or additional commentary."""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Please enhance this resume content:\n\n{content}")
        ]
        
        chain = self.llm | self.output_parser
        return await chain.ainvoke(messages)
    
    async def generate_summary(
        self, 
        profile_data: Dict[str, Any]
    ) -> str:
        """Generate a professional summary from profile data."""
        system_prompt = """You are a professional resume writer specializing in creating compelling professional summaries.

Create a concise, impactful professional summary (2-3 sentences, max 150 words) that:
- Highlights key strengths and expertise
- Mentions years of experience and industry focus
- Includes 1-2 key achievements or skills
- Uses active voice and strong language
- Is ATS-optimized with relevant keywords

Provide only the professional summary without explanations."""

        # Extract relevant information from profile data
        personal_info = profile_data.get('personal_info', {})
        work_experience = profile_data.get('work_experience', [])
        skills = profile_data.get('skills', [])
        education = profile_data.get('education', [])
        
        profile_summary = f"""
Name: {personal_info.get('full_name', 'N/A')}
Email: {personal_info.get('email', 'N/A')}
Current Summary: {personal_info.get('summary', 'N/A')}

Work Experience: {len(work_experience)} positions
Latest Position: {work_experience[0].get('position', 'N/A') if work_experience else 'N/A'}
Latest Company: {work_experience[0].get('company', 'N/A') if work_experience else 'N/A'}

Top Skills: {', '.join([skill.get('name', '') for skill in skills[:5]])}
Education: {education[0].get('degree', 'N/A') if education else 'N/A'}
"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create a professional summary from this profile data:\n\n{profile_summary}")
        ]
        
        chain = self.llm | self.output_parser
        return await chain.ainvoke(messages)
    
    async def optimize_job_matching(
        self,
        resume_content: str,
        job_description: str
    ) -> Dict[str, Any]:
        """Optimize resume content for specific job matching."""
        system_prompt = """You are an expert ATS optimization specialist and career counselor.

Analyze the provided resume content against the job description and provide optimization recommendations.

Return your analysis in this JSON format:
{
    "match_score": 85,
    "optimized_content": "enhanced resume content here",
    "missing_keywords": ["keyword1", "keyword2"],
    "recommended_additions": ["skill1", "experience2"],
    "ats_compatibility": "high|medium|low",
    "improvement_suggestions": ["suggestion1", "suggestion2"]
}

Focus on:
- Keyword optimization without keyword stuffing
- Skills alignment with job requirements
- Experience relevance and presentation
- ATS compatibility improvements"""

        content = f"""
JOB DESCRIPTION:
{job_description}

CURRENT RESUME CONTENT:
{resume_content}
"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=content)
        ]
        
        chain = self.llm | self.output_parser
        result = await chain.ainvoke(messages)
        
        try:
            import json
            return json.loads(result)
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            return {
                "match_score": 75,
                "optimized_content": result,
                "missing_keywords": [],
                "recommended_additions": [],
                "ats_compatibility": "medium",
                "improvement_suggestions": ["Review and optimize content manually"]
            }


# Factory function for dependency injection
def create_ai_service(settings: Settings) -> AIService:
    """Create AI service instance based on configuration."""
    return LangChainAIService(settings)