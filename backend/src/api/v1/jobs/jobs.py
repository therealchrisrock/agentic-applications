from fastapi import APIRouter, Depends
from uuid import UUID
from typing import List, Dict, Any

from ...dependencies import get_current_user_id

router = APIRouter()


@router.get("/")
async def list_jobs(
    user_id: UUID = Depends(get_current_user_id),
) -> List[Dict[str, Any]]:
    # TODO: Implement job listing using query handlers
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
