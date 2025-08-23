from typing import Optional
from ...shared.application.base_query import BaseQuery
from ..dtos.job_dto import JobSearchRequestDTO


class JobSearchQuery(BaseQuery):
    def __init__(
        self,
        query: str = "software engineer",
        location: Optional[str] = None,
        job_type: Optional[str] = None,
        is_remote: Optional[bool] = None,
        salary_min: Optional[int] = None,
        date_posted: Optional[str] = None,
        results_wanted: int = 50,
        easy_apply: Optional[bool] = None
    ):
        self.search_request = JobSearchRequestDTO(
            query=query,
            location=location,
            job_type=job_type,
            is_remote=is_remote,
            salary_min=salary_min,
            date_posted=date_posted,
            results_wanted=results_wanted,
            easy_apply=easy_apply
        )