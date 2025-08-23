from typing import Optional
from src.shared.application.base_query import BaseQuery


class JobSearchQuery(BaseQuery):
    query: str = "software engineer"
    location: Optional[str] = None
    job_type: Optional[str] = None
    is_remote: Optional[bool] = None
    salary_min: Optional[int] = None
    date_posted: Optional[str] = None
    results_wanted: int = 50
    easy_apply: Optional[bool] = None