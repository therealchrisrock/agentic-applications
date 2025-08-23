"""
OpenAI Implementation of AI Service for Resume Enhancement
"""
import os
import json
from typing import Dict, List, Optional, Any
import openai
from openai import AsyncOpenAI
import asyncio
from datetime import datetime

from src.domains.resume.domain.services.ai_service_interface import (
    AIServiceInterface,
    EnhancementResult,
    TailoringResult,
    KeywordOptimizationResult,
    ToneType,
    OptimizationLevel
)
from src.config.settings import settings


class OpenAIResumeService(AIServiceInterface):
    """OpenAI implementation for resume enhancement"""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize OpenAI service with API key"""
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        if not self.api_key:
            raise ValueError("OpenAI API key is required")
        
        self.client = AsyncOpenAI(api_key=self.api_key)
        self.model = "gpt-4-turbo-preview"  # Can be configured
        self.max_retries = 3
        self.timeout = 30
    
    async def _make_request(self, messages: List[Dict], temperature: float = 0.7) -> str:
        """Make a request to OpenAI API with retry logic"""
        for attempt in range(self.max_retries):
            try:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=2000,
                    timeout=self.timeout
                )
                return response.choices[0].message.content
            except Exception as e:
                if attempt == self.max_retries - 1:
                    raise
                await asyncio.sleep(2 ** attempt)  # Exponential backoff
    
    async def enhance_content(
        self, 
        text: str, 
        context: Optional[Dict[str, Any]] = None,
        preserve_facts: bool = True
    ) -> EnhancementResult:
        """Enhance resume content for professional quality"""
        
        system_prompt = """You are an expert resume writer and career coach. 
        Your task is to enhance resume content to make it more professional, impactful, and ATS-friendly.
        
        Guidelines:
        1. Use strong action verbs
        2. Quantify achievements where possible
        3. Maintain truthfulness - do not fabricate information
        4. Ensure clarity and conciseness
        5. Use industry-appropriate terminology
        6. Fix grammar and spelling errors
        7. Improve sentence structure and flow"""
        
        if preserve_facts:
            system_prompt += "\n8. IMPORTANT: Preserve all factual information - only improve presentation"
        
        user_prompt = f"""Enhance the following resume content:

{text}

Context: {json.dumps(context) if context else 'General professional'}

Return the enhanced version that maintains the same information but presents it more effectively."""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        enhanced_text = await self._make_request(messages, temperature=0.5)
        
        # Generate list of changes made
        changes_prompt = f"""Compare these two versions and list the key improvements made:

Original: {text}

Enhanced: {enhanced_text}

List 3-5 specific improvements in bullet points."""
        
        changes_messages = [
            {"role": "system", "content": "You are a content analyzer."},
            {"role": "user", "content": changes_prompt}
        ]
        
        changes_response = await self._make_request(changes_messages, temperature=0.3)
        changes_made = [line.strip("- •").strip() 
                       for line in changes_response.split("\n") 
                       if line.strip().startswith(("-", "•"))]
        
        return EnhancementResult(
            enhanced_content=enhanced_text,
            changes_made=changes_made[:5],  # Limit to 5 changes
            confidence_score=0.85,  # Base confidence score
            suggestions=[]
        )
    
    async def tailor_to_job(
        self, 
        content: str, 
        job_description: str,
        optimization_level: OptimizationLevel = OptimizationLevel.MODERATE
    ) -> TailoringResult:
        """Tailor resume content to a specific job description"""
        
        optimization_instructions = {
            OptimizationLevel.LIGHT: "Make subtle adjustments to better align with the job",
            OptimizationLevel.MODERATE: "Optimize content to highlight relevant experience and skills",
            OptimizationLevel.AGGRESSIVE: "Maximize alignment with job requirements, reorder and emphasize matching qualifications"
        }
        
        system_prompt = f"""You are an expert resume optimization specialist.
        Tailor the resume content to match the job description.
        
        Optimization Level: {optimization_level.value}
        Instructions: {optimization_instructions[optimization_level]}
        
        Guidelines:
        1. Identify key requirements from the job description
        2. Highlight matching skills and experience
        3. Use similar terminology and keywords from the job posting
        4. Reorder content to prioritize relevant items
        5. Maintain truthfulness - do not add false information"""
        
        user_prompt = f"""Job Description:
{job_description}

Current Resume Content:
{content}

Provide the tailored version optimized for this specific job."""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        tailored_content = await self._make_request(messages, temperature=0.6)
        
        # Extract matched keywords
        keyword_prompt = f"""Identify keywords from the job description that appear in the tailored resume:

Job Description: {job_description}
Tailored Resume: {tailored_content}

List the matching keywords (max 15)."""
        
        keyword_messages = [
            {"role": "system", "content": "You are a keyword analyzer."},
            {"role": "user", "content": keyword_prompt}
        ]
        
        keywords_response = await self._make_request(keyword_messages, temperature=0.3)
        matched_keywords = [k.strip() for k in keywords_response.split(",") if k.strip()][:15]
        
        # Calculate match score (simplified)
        job_words = set(job_description.lower().split())
        resume_words = set(tailored_content.lower().split())
        common_words = job_words.intersection(resume_words)
        match_score = min(len(common_words) / max(len(job_words) * 0.3, 1), 1.0)
        
        recommendations = [
            "Consider adding more quantifiable achievements",
            "Ensure all technical skills mentioned in the job are highlighted",
            "Review the professional summary to align with the role"
        ]
        
        return TailoringResult(
            tailored_content=tailored_content,
            match_score=match_score,
            matched_keywords=matched_keywords,
            recommendations=recommendations,
            sections_reordered=optimization_level != OptimizationLevel.LIGHT
        )
    
    async def optimize_keywords(
        self, 
        content: str, 
        target_keywords: List[str],
        max_density: float = 0.03
    ) -> KeywordOptimizationResult:
        """Optimize content with target keywords for ATS systems"""
        
        system_prompt = f"""You are an ATS optimization expert.
        Naturally incorporate the target keywords into the resume content.
        
        Guidelines:
        1. Keywords should fit naturally - no keyword stuffing
        2. Maintain readability and professional tone
        3. Target keyword density should not exceed {max_density*100}%
        4. Use variations and related terms where appropriate
        5. Preserve the original meaning and facts"""
        
        user_prompt = f"""Content to optimize:
{content}

Target Keywords: {', '.join(target_keywords)}

Provide the optimized version with these keywords naturally incorporated."""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        optimized_content = await self._make_request(messages, temperature=0.5)
        
        # Calculate keyword density
        word_count = len(optimized_content.split())
        keyword_density = {}
        keywords_added = []
        
        for keyword in target_keywords:
            count = optimized_content.lower().count(keyword.lower())
            density = count / word_count if word_count > 0 else 0
            keyword_density[keyword] = density
            if count > 0 and keyword.lower() not in content.lower():
                keywords_added.append(keyword)
        
        # Calculate ATS score (simplified)
        keywords_present = sum(1 for k in target_keywords if k.lower() in optimized_content.lower())
        ats_score = keywords_present / len(target_keywords) if target_keywords else 0
        
        return KeywordOptimizationResult(
            optimized_content=optimized_content,
            keywords_added=keywords_added,
            keyword_density=keyword_density,
            ats_score=ats_score
        )
    
    async def improve_tone(
        self, 
        content: str, 
        tone: ToneType,
        maintain_personality: bool = True
    ) -> EnhancementResult:
        """Adjust the tone of content while maintaining meaning"""
        
        tone_descriptions = {
            ToneType.PROFESSIONAL: "formal, polished, and business-appropriate",
            ToneType.EXECUTIVE: "authoritative, strategic, and leadership-focused",
            ToneType.CREATIVE: "innovative, dynamic, and engaging",
            ToneType.TECHNICAL: "precise, detailed, and expertise-focused",
            ToneType.ACADEMIC: "scholarly, research-oriented, and analytical",
            ToneType.CONVERSATIONAL: "approachable, personable, and relatable"
        }
        
        system_prompt = f"""You are a professional writing coach.
        Adjust the tone of the content to be {tone_descriptions[tone]}.
        
        Guidelines:
        1. Preserve all factual information
        2. Maintain the core message and meaning
        3. {'Keep some personal voice and style' if maintain_personality else 'Standardize the voice'}
        4. Ensure consistency throughout"""
        
        user_prompt = f"""Adjust the tone of this content:

{content}

Target tone: {tone.value}"""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        adjusted_content = await self._make_request(messages, temperature=0.6)
        
        changes_made = [f"Adjusted tone to be more {tone.value}"]
        
        return EnhancementResult(
            enhanced_content=adjusted_content,
            changes_made=changes_made,
            confidence_score=0.9,
            suggestions=[]
        )
    
    async def generate_bullets(
        self, 
        raw_description: str,
        role: str,
        max_bullets: int = 5,
        include_metrics: bool = True
    ) -> List[str]:
        """Generate professional bullet points from raw description"""
        
        system_prompt = f"""You are an expert resume writer.
        Convert the raw description into professional resume bullet points.
        
        Guidelines:
        1. Start each bullet with a strong action verb
        2. {'Include quantifiable metrics and results' if include_metrics else 'Focus on responsibilities and achievements'}
        3. Keep bullets concise (1-2 lines max)
        4. Use past tense for previous roles, present for current
        5. Highlight impact and value delivered
        6. Make each bullet unique and specific"""
        
        user_prompt = f"""Role: {role}

Raw Description:
{raw_description}

Generate up to {max_bullets} professional bullet points."""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        response = await self._make_request(messages, temperature=0.7)
        
        # Parse bullets from response
        bullets = []
        for line in response.split("\n"):
            line = line.strip()
            if line and (line.startswith("•") or line.startswith("-") or line[0].isalpha()):
                bullet = line.lstrip("•-").strip()
                if bullet:
                    bullets.append(bullet)
        
        return bullets[:max_bullets]
    
    async def suggest_skills(
        self,
        current_skills: List[str],
        job_description: str,
        industry: Optional[str] = None,
        max_suggestions: int = 10
    ) -> List[Dict[str, Any]]:
        """Suggest relevant skills based on job description"""
        
        system_prompt = f"""You are a career advisor and skills analyst.
        Suggest relevant skills that would strengthen a resume for this job.
        
        Industry: {industry or 'General'}
        
        Focus on:
        1. Skills mentioned in the job description not in current skills
        2. Related/complementary skills valuable for the role
        3. Industry-standard skills for this position
        4. Both technical and soft skills"""
        
        user_prompt = f"""Current Skills: {', '.join(current_skills)}

Job Description:
{job_description}

Suggest up to {max_suggestions} additional skills with relevance scores (0-1)."""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        response = await self._make_request(messages, temperature=0.6)
        
        # Parse suggestions (simplified parsing)
        suggestions = []
        for line in response.split("\n"):
            if line.strip():
                # Try to extract skill and score
                parts = line.split("-")
                if len(parts) >= 2:
                    skill = parts[0].strip().lstrip("•").strip()
                    try:
                        # Try to find a score in the line
                        import re
                        score_match = re.search(r'(\d\.\d+|\d)', line)
                        score = float(score_match.group()) if score_match else 0.7
                    except:
                        score = 0.7
                    
                    if skill and skill.lower() not in [s.lower() for s in current_skills]:
                        suggestions.append({
                            "skill": skill,
                            "relevance_score": min(score, 1.0),
                            "category": "technical" if any(tech in skill.lower() 
                                                          for tech in ["python", "java", "sql", "api", "cloud"]) 
                                       else "soft"
                        })
        
        return suggestions[:max_suggestions]
    
    async def analyze_job_fit(
        self,
        resume_content: str,
        job_description: str
    ) -> Dict[str, Any]:
        """Analyze how well a resume fits a job description"""
        
        system_prompt = """You are a recruiting expert and resume analyzer.
        Analyze the fit between a resume and job description.
        
        Provide:
        1. Overall match score (0-100)
        2. Strengths (what matches well)
        3. Gaps (what's missing)
        4. Recommendations for improvement"""
        
        user_prompt = f"""Job Description:
{job_description}

Resume:
{resume_content}

Provide a detailed fit analysis."""
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        response = await self._make_request(messages, temperature=0.5)
        
        # Parse response (simplified)
        analysis = {
            "match_score": 75,  # Would be extracted from response
            "strengths": [
                "Strong technical skills alignment",
                "Relevant industry experience"
            ],
            "gaps": [
                "Missing specific certification mentioned",
                "Limited leadership experience shown"
            ],
            "recommendations": [
                "Highlight project management experience",
                "Add relevant certifications section",
                "Quantify achievements with metrics"
            ],
            "detailed_analysis": response
        }
        
        return analysis