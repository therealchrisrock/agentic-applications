from fastapi import APIRouter

from .auth.auth import router as auth_router
from .templates.template_endpoints import router as templates_router
from .profiles.profile_endpoints import router as profiles_router
from .resumes.resume_endpoints import router as resumes_router
from .jobs.jobs import router as jobs_router
from .ai.ai_router import router as ai_router

api_v1_router = APIRouter()

# Authentication endpoints
api_v1_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])

# Template endpoints
api_v1_router.include_router(templates_router, prefix="/templates", tags=["Templates"])

# Profile endpoints
api_v1_router.include_router(profiles_router, prefix="/profiles", tags=["Profiles"])

# Resume endpoints
api_v1_router.include_router(resumes_router, prefix="/resumes", tags=["Resumes"])

# Jobs endpoints
api_v1_router.include_router(jobs_router, prefix="/jobs", tags=["Jobs"])

# AI endpoints
api_v1_router.include_router(ai_router, prefix="/ai", tags=["AI Services"])

# Health check
@api_v1_router.get("/health")
async def health_check():
    return {"status": "healthy", "message": "Infrastructure layer operational"}
