from typing import Any
import logging

from ....shared.application.base_handler import BaseHandler
from ...infrastructure.services.job_search_service import JobSearchService
from ..queries.job_search_query import JobSearchQuery
from ..dtos.job_dto import JobSearchResponseDTO

logger = logging.getLogger(__name__)


class JobSearchHandler(BaseHandler):
    def __init__(self, job_search_service: JobSearchService):
        self.job_search_service = job_search_service

    async def handle(self, query: JobSearchQuery) -> JobSearchResponseDTO:
        """Handle job search query"""
        try:
            logger.info(f"Handling job search query: {query.search_request.query}")
            
            response = await self.job_search_service.search_jobs(query.search_request)
            
            logger.info(f"Job search completed: found {response.total_found} jobs")
            
            return response
            
        except Exception as e:
            logger.error(f"Error handling job search query: {e}")
            raise