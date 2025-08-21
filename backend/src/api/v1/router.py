from fastapi import APIRouter

from .ai.personalization import router as personalization_router
from .ai.generation import router as generation_router
from .ai.analysis import router as analysis_router
from .resumes.resumes import router as resumes_router
from .templates.templates import router as templates_router
from .jobs.jobs import router as jobs_router

api_v1_router = APIRouter()

api_v1_router.include_router(
    personalization_router, prefix="/ai/personalization", tags=["AI Personalization"]
)
api_v1_router.include_router(
    generation_router, prefix="/ai/generation", tags=["AI Generation"]
)
api_v1_router.include_router(
    analysis_router, prefix="/ai/analysis", tags=["AI Analysis"]
)
api_v1_router.include_router(resumes_router, prefix="/resumes", tags=["Resumes"])
api_v1_router.include_router(templates_router, prefix="/templates", tags=["Templates"])
api_v1_router.include_router(jobs_router, prefix="/jobs", tags=["Jobs"])
