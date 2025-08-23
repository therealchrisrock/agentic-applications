"""Resume enhancement service using LangChain AI."""
from typing import Dict, Any, Optional, List
from uuid import UUID

from src.shared.infrastructure.ai_service import AIService
from ...domain.resume_aggregate import Resume
from ...domain.resume_repository import ResumeRepository
from ..commands.enhance_resume_command import EnhanceResumeCommand
from ..commands.optimize_resume_command import OptimizeResumeCommand


class ResumeEnhancementService:
    """Service for AI-powered resume enhancement and optimization."""
    
    def __init__(
        self, 
        ai_service: AIService,
        resume_repository: ResumeRepository
    ):
        self.ai_service = ai_service
        self.resume_repository = resume_repository
    
    async def enhance_resume(self, command: EnhanceResumeCommand) -> Resume:
        """Enhance resume content using AI."""
        # Get the existing resume
        resume = await self.resume_repository.get_by_id(command.resume_id)
        if not resume:
            raise ValueError(f"Resume not found: {command.resume_id}")
        
        # Extract content from resume
        resume_content = self._extract_resume_content(resume)
        
        # Enhance content using AI
        enhanced_content = await self.ai_service.enhance_resume_content(
            content=resume_content,
            job_description=command.job_description,
            tone=command.tone or "professional"
        )
        
        # Update resume with enhanced content
        enhanced_resume = resume.create_enhanced_version(
            enhanced_content=enhanced_content,
            enhancement_type="ai_enhanced"
        )
        
        # Save the enhanced resume
        await self.resume_repository.save(enhanced_resume)
        
        return enhanced_resume
    
    async def optimize_for_job(self, command: OptimizeResumeCommand) -> Dict[str, Any]:
        """Optimize resume for specific job description."""
        # Get the existing resume
        resume = await self.resume_repository.get_by_id(command.resume_id)
        if not resume:
            raise ValueError(f"Resume not found: {command.resume_id}")
        
        # Extract content from resume
        resume_content = self._extract_resume_content(resume)
        
        # Get optimization recommendations
        optimization_result = await self.ai_service.optimize_job_matching(
            resume_content=resume_content,
            job_description=command.job_description
        )
        
        # If requested, create optimized version
        if command.create_optimized_version:
            optimized_resume = resume.create_enhanced_version(
                enhanced_content=optimization_result["optimized_content"],
                enhancement_type="job_optimized",
                job_description=command.job_description
            )
            
            await self.resume_repository.save(optimized_resume)
            optimization_result["optimized_resume_id"] = optimized_resume.id
        
        return optimization_result
    
    async def generate_professional_summary(
        self, 
        profile_data: Dict[str, Any]
    ) -> str:
        """Generate AI-powered professional summary from profile data."""
        return await self.ai_service.generate_summary(profile_data)
    
    async def bulk_enhance_resumes(
        self, 
        resume_ids: List[str],
        enhancement_options: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Enhance multiple resumes in bulk."""
        results = []
        
        for resume_id in resume_ids:
            try:
                command = EnhanceResumeCommand(
                    resume_id=resume_id,
                    job_description=enhancement_options.get("job_description"),
                    tone=enhancement_options.get("tone", "professional")
                )
                
                enhanced_resume = await self.enhance_resume(command)
                
                results.append({
                    "resume_id": resume_id,
                    "enhanced_resume_id": enhanced_resume.id,
                    "status": "success"
                })
            except Exception as e:
                results.append({
                    "resume_id": resume_id,
                    "status": "error",
                    "error": str(e)
                })
        
        return results
    
    def _extract_resume_content(self, resume: Resume) -> str:
        """Extract text content from resume for AI processing."""
        content_parts = []
        
        # Add basic info
        content_parts.append(f"Resume Title: {resume.title}")
        content_parts.append(f"User ID: {resume.user_id}")
        content_parts.append(f"Template ID: {resume.template_id}")
        content_parts.append(f"Status: {resume.status.value}")
        
        # Add metadata if available
        if resume.metadata:
            if resume.metadata.job_title:
                content_parts.append(f"Target Job: {resume.metadata.job_title}")
            if resume.metadata.company:
                content_parts.append(f"Target Company: {resume.metadata.company}")
            if resume.metadata.target_industry:
                content_parts.append(f"Target Industry: {resume.metadata.target_industry}")
            if resume.metadata.experience_level:
                content_parts.append(f"Experience Level: {resume.metadata.experience_level}")
        
        # Extract structured data from resume content
        if resume.content and resume.content.structured_data:
            import json
            try:
                structured_content = json.dumps(resume.content.structured_data, indent=2)
                content_parts.append("Structured Content:")
                content_parts.append(structured_content)
            except (TypeError, ValueError):
                content_parts.append(f"Structured Content: {str(resume.content.structured_data)}")
        
        # Add rendered blocks if available
        if resume.content and resume.content.rendered_blocks:
            content_parts.append("Rendered Blocks:")
            for i, block in enumerate(resume.content.rendered_blocks):
                content_parts.append(f"Block {i+1}: {json.dumps(block, indent=2) if isinstance(block, dict) else str(block)}")
        
        # Add generated HTML content if available
        if resume.content and resume.content.generated_html:
            content_parts.append("Generated HTML:")
            content_parts.append(resume.content.generated_html)
        
        return "\n\n".join(content_parts)


