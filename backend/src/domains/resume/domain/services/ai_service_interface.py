"""
AI Service Interface for Resume Enhancement
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum


class ToneType(Enum):
    """Available tone types for content enhancement"""
    PROFESSIONAL = "professional"
    EXECUTIVE = "executive"
    CREATIVE = "creative"
    TECHNICAL = "technical"
    ACADEMIC = "academic"
    CONVERSATIONAL = "conversational"


class OptimizationLevel(Enum):
    """Optimization levels for job tailoring"""
    LIGHT = "light"  # Minor adjustments
    MODERATE = "moderate"  # Balanced optimization
    AGGRESSIVE = "aggressive"  # Maximum tailoring


@dataclass
class EnhancementResult:
    """Result of content enhancement"""
    enhanced_content: str
    changes_made: List[str]
    confidence_score: float
    suggestions: Optional[List[str]] = None


@dataclass
class TailoringResult:
    """Result of job tailoring"""
    tailored_content: str
    match_score: float
    matched_keywords: List[str]
    recommendations: List[str]
    sections_reordered: bool = False


@dataclass
class KeywordOptimizationResult:
    """Result of keyword optimization"""
    optimized_content: str
    keywords_added: List[str]
    keyword_density: Dict[str, float]
    ats_score: float


class AIServiceInterface(ABC):
    """Abstract interface for AI-powered resume enhancement services"""
    
    @abstractmethod
    async def enhance_content(
        self, 
        text: str, 
        context: Optional[Dict[str, Any]] = None,
        preserve_facts: bool = True
    ) -> EnhancementResult:
        """
        Enhance resume content for professional quality.
        
        Args:
            text: The content to enhance
            context: Additional context (job title, industry, etc.)
            preserve_facts: Whether to maintain factual accuracy
            
        Returns:
            EnhancementResult with enhanced content and metadata
        """
        pass
    
    @abstractmethod
    async def tailor_to_job(
        self, 
        content: str, 
        job_description: str,
        optimization_level: OptimizationLevel = OptimizationLevel.MODERATE
    ) -> TailoringResult:
        """
        Tailor resume content to a specific job description.
        
        Args:
            content: The resume content to tailor
            job_description: Target job description
            optimization_level: How aggressively to tailor
            
        Returns:
            TailoringResult with tailored content and match analysis
        """
        pass
    
    @abstractmethod
    async def optimize_keywords(
        self, 
        content: str, 
        target_keywords: List[str],
        max_density: float = 0.03  # 3% keyword density max
    ) -> KeywordOptimizationResult:
        """
        Optimize content with target keywords for ATS systems.
        
        Args:
            content: The content to optimize
            target_keywords: Keywords to incorporate
            max_density: Maximum keyword density to maintain
            
        Returns:
            KeywordOptimizationResult with optimized content
        """
        pass
    
    @abstractmethod
    async def improve_tone(
        self, 
        content: str, 
        tone: ToneType,
        maintain_personality: bool = True
    ) -> EnhancementResult:
        """
        Adjust the tone of content while maintaining meaning.
        
        Args:
            content: The content to adjust
            tone: Target tone type
            maintain_personality: Whether to preserve personal voice
            
        Returns:
            EnhancementResult with tone-adjusted content
        """
        pass
    
    @abstractmethod
    async def generate_bullets(
        self, 
        raw_description: str,
        role: str,
        max_bullets: int = 5,
        include_metrics: bool = True
    ) -> List[str]:
        """
        Generate professional bullet points from raw description.
        
        Args:
            raw_description: Raw job description or achievements
            role: Job role for context
            max_bullets: Maximum number of bullets to generate
            include_metrics: Whether to include quantifiable metrics
            
        Returns:
            List of professional bullet points
        """
        pass
    
    @abstractmethod
    async def suggest_skills(
        self,
        current_skills: List[str],
        job_description: str,
        industry: Optional[str] = None,
        max_suggestions: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Suggest relevant skills based on job description.
        
        Args:
            current_skills: User's current skills
            job_description: Target job description
            industry: Industry context
            max_suggestions: Maximum suggestions to return
            
        Returns:
            List of skill suggestions with relevance scores
        """
        pass
    
    @abstractmethod
    async def analyze_job_fit(
        self,
        resume_content: str,
        job_description: str
    ) -> Dict[str, Any]:
        """
        Analyze how well a resume fits a job description.
        
        Args:
            resume_content: Full resume content
            job_description: Target job description
            
        Returns:
            Analysis including match score, gaps, and recommendations
        """
        pass