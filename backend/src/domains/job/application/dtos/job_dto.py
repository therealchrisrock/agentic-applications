from datetime import datetime
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel

from src.shared.application.base_dto import BaseDTO


class JobLocationDTO(BaseModel):
    city: str
    state: Optional[str] = None
    country: str = "US"


class JobSalaryDTO(BaseModel):
    min_salary: Optional[float] = None
    max_salary: Optional[float] = None
    currency: str = "USD"
    interval: str = "yearly"


class JobDTO(BaseDTO):
    id: UUID
    title: str
    company: str
    location: JobLocationDTO
    description: str
    source: str
    external_url: str
    date_posted: datetime
    job_type: Optional[str] = None
    salary: Optional[JobSalaryDTO] = None
    benefits: List[str] = []
    requirements: List[str] = []
    is_remote: bool = False
    relevance_score: Optional[float] = None
    created_at: datetime


class JobSearchRequestDTO(BaseModel):
    query: str = "software engineer"
    location: Optional[str] = None
    job_type: Optional[str] = None  # full_time, part_time, contract, internship
    is_remote: Optional[bool] = None
    salary_min: Optional[int] = None
    date_posted: Optional[str] = None  # today, 3days, week, month
    results_wanted: int = 50
    easy_apply: Optional[bool] = None


class JobSearchResponseDTO(BaseModel):
    jobs: List[JobDTO]
    total_found: int
    search_metadata: dict