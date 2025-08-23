"""Unit tests for JobSearchHandler."""

import pytest
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime
from uuid import uuid4

from src.domains.job.application.handlers.job_search_handler import JobSearchHandler
from src.domains.job.application.queries.job_search_query import JobSearchQuery
from src.domains.job.application.dtos.job_dto import (
    JobSearchResponseDTO, 
    JobDTO, 
    JobLocationDTO, 
    JobSalaryDTO
)


class TestJobSearchHandler:
    """Test cases for JobSearchHandler."""

    def setup_method(self):
        """Set up test fixtures."""
        self.mock_service = Mock()
        self.handler = JobSearchHandler(self.mock_service)

    def test_init(self):
        """Test handler initialization."""
        assert self.handler.job_search_service == self.mock_service

    @pytest.mark.asyncio
    async def test_handle_success(self):
        """Test successful job search handling."""
        # Arrange
        query = JobSearchQuery(
            query="python developer",
            location="Austin, TX",
            job_type="full_time",
            results_wanted=25
        )
        
        # Create mock response
        mock_job = JobDTO(
            id=uuid4(),
            title="Python Developer",
            company="Tech Corp",
            location=JobLocationDTO(city="Austin", state="TX", country="US"),
            description="Develop Python applications",
            source="indeed",
            external_url="https://indeed.com/job/123",
            date_posted=datetime.now(),
            created_at=datetime.now()
        )
        
        mock_response = JobSearchResponseDTO(
            jobs=[mock_job],
            total_found=1,
            search_metadata={
                "search_term": "python developer",
                "location": "Austin, TX",
                "raw_results": 1,
                "filtered_results": 1
            }
        )
        
        # Mock the service call
        self.mock_service.search_jobs = AsyncMock(return_value=mock_response)
        
        # Act
        result = await self.handler.handle(query)
        
        # Assert
        assert result == mock_response
        self.mock_service.search_jobs.assert_called_once()
        
        # Verify the search request was created correctly from the query
        call_args = self.mock_service.search_jobs.call_args[0][0]  # Get the JobSearchRequestDTO
        assert call_args.query == "python developer"
        assert call_args.location == "Austin, TX"
        assert call_args.job_type == "full_time"
        assert call_args.results_wanted == 25

    @pytest.mark.asyncio
    async def test_handle_with_all_parameters(self):
        """Test handling with all query parameters."""
        query = JobSearchQuery(
            query="senior software engineer",
            location="San Francisco, CA",
            job_type="full_time",
            is_remote=True,
            salary_min=120000,
            date_posted="week",
            results_wanted=50,
            easy_apply=True
        )
        
        mock_response = JobSearchResponseDTO(
            jobs=[],
            total_found=0,
            search_metadata={"message": "No jobs found"}
        )
        
        self.mock_service.search_jobs = AsyncMock(return_value=mock_response)
        
        # Act
        result = await self.handler.handle(query)
        
        # Assert
        call_args = self.mock_service.search_jobs.call_args[0][0]
        assert call_args.query == "senior software engineer"
        assert call_args.location == "San Francisco, CA"
        assert call_args.job_type == "full_time"
        assert call_args.is_remote is True
        assert call_args.salary_min == 120000
        assert call_args.date_posted == "week"
        assert call_args.results_wanted == 50
        assert call_args.easy_apply is True

    @pytest.mark.asyncio
    async def test_handle_with_minimal_parameters(self):
        """Test handling with minimal query parameters."""
        query = JobSearchQuery()  # Use all defaults
        
        mock_response = JobSearchResponseDTO(
            jobs=[],
            total_found=0,
            search_metadata={"message": "No jobs found"}
        )
        
        self.mock_service.search_jobs = AsyncMock(return_value=mock_response)
        
        # Act
        result = await self.handler.handle(query)
        
        # Assert
        call_args = self.mock_service.search_jobs.call_args[0][0]
        assert call_args.query == "software engineer"  # Default value
        assert call_args.location is None
        assert call_args.job_type is None
        assert call_args.is_remote is None
        assert call_args.salary_min is None
        assert call_args.date_posted is None
        assert call_args.results_wanted == 50  # Default value
        assert call_args.easy_apply is None

    @pytest.mark.asyncio
    async def test_handle_multiple_jobs(self):
        """Test handling response with multiple jobs."""
        query = JobSearchQuery(query="data scientist", results_wanted=10)
        
        # Create multiple mock jobs
        jobs = []
        for i in range(3):
            job = JobDTO(
                id=uuid4(),
                title=f"Data Scientist {i+1}",
                company=f"Company {i+1}",
                location=JobLocationDTO(city="Seattle", state="WA", country="US"),
                description=f"Data science role {i+1}",
                source="indeed",
                external_url=f"https://indeed.com/job/{i+1}",
                date_posted=datetime.now(),
                salary=JobSalaryDTO(
                    min_salary=100000.0 + (i * 10000),
                    max_salary=130000.0 + (i * 10000),
                    currency="USD",
                    interval="yearly"
                ),
                created_at=datetime.now()
            )
            jobs.append(job)
        
        mock_response = JobSearchResponseDTO(
            jobs=jobs,
            total_found=3,
            search_metadata={
                "search_term": "data scientist",
                "raw_results": 5,
                "filtered_results": 3
            }
        )
        
        self.mock_service.search_jobs = AsyncMock(return_value=mock_response)
        
        # Act
        result = await self.handler.handle(query)
        
        # Assert
        assert len(result.jobs) == 3
        assert result.total_found == 3
        assert all(job.title.startswith("Data Scientist") for job in result.jobs)
        assert all(job.salary is not None for job in result.jobs)

    @pytest.mark.asyncio
    async def test_handle_service_exception(self):
        """Test handling when service throws an exception."""
        query = JobSearchQuery(query="software engineer")
        
        # Mock service to raise an exception
        self.mock_service.search_jobs = AsyncMock(
            side_effect=Exception("Service temporarily unavailable")
        )
        
        # Act & Assert
        with pytest.raises(Exception, match="Service temporarily unavailable"):
            await self.handler.handle(query)

    @pytest.mark.asyncio
    async def test_handle_with_remote_filter(self):
        """Test handling with remote work filter."""
        query = JobSearchQuery(
            query="frontend developer",
            is_remote=True,
            results_wanted=20
        )
        
        # Create mock remote job
        remote_job = JobDTO(
            id=uuid4(),
            title="Remote Frontend Developer",
            company="Remote First Co",
            location=JobLocationDTO(city="Anywhere", state=None, country="US"),
            description="Work from anywhere frontend position",
            source="linkedin",
            external_url="https://linkedin.com/jobs/remote",
            date_posted=datetime.now(),
            is_remote=True,
            created_at=datetime.now()
        )
        
        mock_response = JobSearchResponseDTO(
            jobs=[remote_job],
            total_found=1,
            search_metadata={
                "search_term": "frontend developer",
                "is_remote": True,
                "filtered_results": 1
            }
        )
        
        self.mock_service.search_jobs = AsyncMock(return_value=mock_response)
        
        # Act
        result = await self.handler.handle(query)
        
        # Assert
        assert len(result.jobs) == 1
        assert result.jobs[0].is_remote is True
        assert result.jobs[0].title == "Remote Frontend Developer"
        
        call_args = self.mock_service.search_jobs.call_args[0][0]
        assert call_args.is_remote is True

    @pytest.mark.asyncio
    async def test_handle_with_salary_filter(self):
        """Test handling with salary minimum filter."""
        query = JobSearchQuery(
            query="senior developer",
            salary_min=150000,
            results_wanted=15
        )
        
        # Create mock high-paying job
        high_salary_job = JobDTO(
            id=uuid4(),
            title="Senior Software Architect",
            company="High Pay Corp",
            location=JobLocationDTO(city="San Francisco", state="CA", country="US"),
            description="High-level architecture role",
            source="glassdoor",
            external_url="https://glassdoor.com/jobs/senior",
            date_posted=datetime.now(),
            salary=JobSalaryDTO(
                min_salary=160000.0,
                max_salary=200000.0,
                currency="USD",
                interval="yearly"
            ),
            created_at=datetime.now()
        )
        
        mock_response = JobSearchResponseDTO(
            jobs=[high_salary_job],
            total_found=1,
            search_metadata={
                "search_term": "senior developer",
                "salary_filter_applied": True
            }
        )
        
        self.mock_service.search_jobs = AsyncMock(return_value=mock_response)
        
        # Act
        result = await self.handler.handle(query)
        
        # Assert
        assert len(result.jobs) == 1
        assert result.jobs[0].salary.min_salary >= 150000.0
        
        call_args = self.mock_service.search_jobs.call_args[0][0]
        assert call_args.salary_min == 150000

    @pytest.mark.asyncio
    async def test_handle_with_date_filter(self):
        """Test handling with date posted filter."""
        query = JobSearchQuery(
            query="devops engineer",
            date_posted="today",
            results_wanted=30
        )
        
        recent_job = JobDTO(
            id=uuid4(),
            title="DevOps Engineer",
            company="Infrastructure Co",
            location=JobLocationDTO(city="Portland", state="OR", country="US"),
            description="Manage CI/CD pipelines",
            source="indeed",
            external_url="https://indeed.com/jobs/devops",
            date_posted=datetime.now(),  # Recent posting
            created_at=datetime.now()
        )
        
        mock_response = JobSearchResponseDTO(
            jobs=[recent_job],
            total_found=1,
            search_metadata={
                "search_term": "devops engineer",
                "date_filter": "today"
            }
        )
        
        self.mock_service.search_jobs = AsyncMock(return_value=mock_response)
        
        # Act
        result = await self.handler.handle(query)
        
        # Assert
        call_args = self.mock_service.search_jobs.call_args[0][0]
        assert call_args.date_posted == "today"

    @pytest.mark.asyncio
    @patch('src.domains.job.application.handlers.job_search_handler.logger')
    async def test_handle_logging(self, mock_logger):
        """Test that proper logging occurs during handling."""
        query = JobSearchQuery(query="machine learning engineer")
        
        mock_response = JobSearchResponseDTO(
            jobs=[],
            total_found=0,
            search_metadata={"message": "No jobs found"}
        )
        
        self.mock_service.search_jobs = AsyncMock(return_value=mock_response)
        
        # Act
        await self.handler.handle(query)
        
        # Assert logging calls
        mock_logger.info.assert_any_call("Handling job search query: machine learning engineer")
        mock_logger.info.assert_any_call("Job search completed: found 0 jobs")

    @pytest.mark.asyncio
    @patch('src.domains.job.application.handlers.job_search_handler.logger')
    async def test_handle_error_logging(self, mock_logger):
        """Test that errors are properly logged."""
        query = JobSearchQuery(query="qa engineer")
        
        error_message = "Network timeout occurred"
        self.mock_service.search_jobs = AsyncMock(side_effect=Exception(error_message))
        
        # Act & Assert
        with pytest.raises(Exception):
            await self.handler.handle(query)
        
        # Verify error logging
        mock_logger.error.assert_called_once()
        logged_message = mock_logger.error.call_args[0][0]
        assert "Error handling job search query" in logged_message