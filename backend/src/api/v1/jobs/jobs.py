from fastapi import APIRouter, Depends, Query, HTTPException
from uuid import UUID
from typing import List, Dict, Any, Optional
import logging

from ...dependencies import get_current_user_id
from src.domains.job.application.queries.job_search_query import JobSearchQuery
from src.domains.job.application.handlers.job_search_handler import JobSearchHandler
from src.domains.job.infrastructure.services.job_search_service import JobSearchService
from src.domains.job.application.dtos.job_dto import JobSearchResponseDTO

# Import recommendations routes
from .recommendations import router as recommendations_router

router = APIRouter()
logger = logging.getLogger(__name__)

# Include recommendations subrouter
router.include_router(recommendations_router, tags=["Job Recommendations"])

# Initialize job search service and handler
job_search_service = JobSearchService()
job_search_handler = JobSearchHandler(job_search_service)


@router.get("/search", response_model=JobSearchResponseDTO)
async def search_jobs(
    q: str = Query(default="software engineer", description="Job search query"),
    location: Optional[str] = Query(None, description="Job location (e.g., 'San Francisco, CA')"),
    job_type: Optional[str] = Query(None, description="Job type (full_time, part_time, contract, internship)"),
    is_remote: Optional[bool] = Query(None, description="Filter for remote jobs only"),
    salary_min: Optional[int] = Query(None, description="Minimum salary filter"),
    date_posted: Optional[str] = Query(None, description="Date filter (today, 3days, week, month)"),
    results_wanted: int = Query(default=50, le=1000, description="Number of results wanted (max 1000)"),
    easy_apply: Optional[bool] = Query(None, description="Filter for easy apply jobs only"),
    user_id: UUID = Depends(get_current_user_id),
) -> JobSearchResponseDTO:
    """Search for jobs from Indeed and other job boards"""
    try:
        logger.info(f"User {user_id} searching for jobs: {q}")
        
        search_query = JobSearchQuery(
            query=q,
            location=location,
            job_type=job_type,
            is_remote=is_remote,
            salary_min=salary_min,
            date_posted=date_posted,
            results_wanted=results_wanted,
            easy_apply=easy_apply
        )
        
        response = await job_search_handler.handle(search_query)
        
        logger.info(f"Job search completed for user {user_id}: {response.total_found} jobs found")
        
        return response
        
    except Exception as e:
        logger.error(f"Error in job search for user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Job search failed: {str(e)}")


@router.get("/")
async def list_jobs(
    user_id: UUID = Depends(get_current_user_id),
) -> List[Dict[str, Any]]:
    # TODO: Implement saved job listings using query handlers
    return [
        {
            "id": "job-001",
            "title": "Senior Software Engineer",
            "company": "Tech Corp",
            "status": "applied",
            "applied_at": "2024-01-01T00:00:00Z",
        }
    ]


@router.post("/")
async def create_job_application(
    job_data: Dict[str, Any],
    user_id: UUID = Depends(get_current_user_id),
) -> Dict[str, Any]:
    # TODO: Implement job application creation using command handlers
    return {
        "id": "job-002",
        "title": job_data.get("title"),
        "status": "draft",
        "created_at": "2024-01-01T00:00:00Z",
    }
