from typing import Any
import logging

from src.shared.application.base_handler import BaseQueryHandler
from ...infrastructure.services.job_search_service import JobSearchService
from ..queries.job_search_query import JobSearchQuery
from ..dtos.job_dto import JobSearchResponseDTO

logger = logging.getLogger(__name__)


class JobSearchHandler(BaseQueryHandler[JobSearchQuery, JobSearchResponseDTO]):
    def __init__(self, job_search_service: JobSearchService):
        self.job_search_service = job_search_service

    async def handle(self, query: JobSearchQuery) -> JobSearchResponseDTO:
        """Handle job search query"""
        try:
            logger.info(f"Handling job search query: {query.query}")
            
            # Convert query to JobSearchRequestDTO
            from ..dtos.job_dto import JobSearchRequestDTO
            search_request = JobSearchRequestDTO(
                query=query.query,
                location=query.location,
                job_type=query.job_type,
                is_remote=query.is_remote,
                salary_min=query.salary_min,
                date_posted=query.date_posted,
                results_wanted=query.results_wanted,
                easy_apply=query.easy_apply
            )
            
            response = await self.job_search_service.search_jobs(search_request)
            
            logger.info(f"Job search completed: found {response.total_found} jobs")
            
            return response
            
        except Exception as e:
            logger.error(f"Error handling job search query: {e}")
            raise