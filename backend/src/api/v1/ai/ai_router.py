"""AI-powered resume enhancement endpoints."""
from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.shared.infrastructure.ai_service import AIService, create_ai_service
from src.shared.infrastructure.database import get_database_session
from src.domains.resume.infrastructure.repositories.sqlalchemy_resume_repository import SqlAlchemyResumeRepository
from src.domains.resume.application.services.resume_enhancement_service import ResumeEnhancementService
from src.domains.resume.application.commands.enhance_resume_command import EnhanceResumeCommand
from src.domains.resume.application.commands.optimize_resume_command import OptimizeResumeCommand
from src.config.settings import get_settings


router = APIRouter()


class EnhanceResumeRequest(BaseModel):
    """Request model for resume enhancement."""
    resume_id: str
    job_description: str = None
    tone: str = "professional"


class OptimizeResumeRequest(BaseModel):
    """Request model for resume optimization."""
    resume_id: str
    job_description: str
    create_optimized_version: bool = False


class GenerateSummaryRequest(BaseModel):
    """Request model for professional summary generation."""
    profile_data: Dict[str, Any]


class BulkEnhanceRequest(BaseModel):
    """Request model for bulk resume enhancement."""
    resume_ids: List[str]
    enhancement_options: Dict[str, Any] = {}


async def get_ai_service() -> AIService:
    """Dependency to get AI service."""
    settings = get_settings()
    return create_ai_service(settings)


async def get_enhancement_service(
    ai_service: AIService = Depends(get_ai_service),
    session = Depends(get_database_session)
) -> ResumeEnhancementService:
    """Dependency to get resume enhancement service."""
    resume_repository = SqlAlchemyResumeRepository(session)
    return ResumeEnhancementService(ai_service, resume_repository)


@router.post("/enhance-resume")
async def enhance_resume(
    request: EnhanceResumeRequest,
    service: ResumeEnhancementService = Depends(get_enhancement_service)
):
    """Enhance resume content using AI."""
    try:
        command = EnhanceResumeCommand(
            resume_id=request.resume_id,
            job_description=request.job_description,
            tone=request.tone
        )
        
        enhanced_resume = await service.enhance_resume(command)
        
        return {
            "success": True,
            "enhanced_resume_id": enhanced_resume.id,
            "message": "Resume enhanced successfully"
        }
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Enhancement failed: {str(e)}")


@router.post("/optimize-resume")
async def optimize_resume(
    request: OptimizeResumeRequest,
    service: ResumeEnhancementService = Depends(get_enhancement_service)
):
    """Optimize resume for specific job description."""
    try:
        command = OptimizeResumeCommand(
            resume_id=request.resume_id,
            job_description=request.job_description,
            create_optimized_version=request.create_optimized_version
        )
        
        result = await service.optimize_for_job(command)
        
        return {
            "success": True,
            "optimization_result": result
        }
    
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Optimization failed: {str(e)}")


@router.post("/generate-summary")
async def generate_professional_summary(
    request: GenerateSummaryRequest,
    service: ResumeEnhancementService = Depends(get_enhancement_service)
):
    """Generate AI-powered professional summary."""
    try:
        summary = await service.generate_professional_summary(request.profile_data)
        
        return {
            "success": True,
            "professional_summary": summary
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summary generation failed: {str(e)}")


@router.post("/bulk-enhance")
async def bulk_enhance_resumes(
    request: BulkEnhanceRequest,
    service: ResumeEnhancementService = Depends(get_enhancement_service)
):
    """Enhance multiple resumes in bulk."""
    try:
        results = await service.bulk_enhance_resumes(
            resume_ids=request.resume_ids,
            enhancement_options=request.enhancement_options
        )
        
        successful_count = sum(1 for r in results if r["status"] == "success")
        failed_count = len(results) - successful_count
        
        return {
            "success": True,
            "total_processed": len(results),
            "successful": successful_count,
            "failed": failed_count,
            "results": results
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Bulk enhancement failed: {str(e)}")


@router.get("/health")
async def ai_health_check(ai_service: AIService = Depends(get_ai_service)):
    """Check AI service health."""
    try:
        # Test with a simple request
        test_result = await ai_service.generate_summary({
            "personal_info": {"full_name": "Test User"},
            "work_experience": [],
            "skills": [],
            "education": []
        })
        
        return {
            "status": "healthy",
            "provider": ai_service.settings.llm_provider,
            "test_successful": bool(test_result)
        }
    
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }