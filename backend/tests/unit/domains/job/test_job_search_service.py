"""Unit tests for JobSearchService."""

import pytest
from unittest.mock import Mock, patch, MagicMock
import pandas as pd
from datetime import datetime

from src.domains.job.infrastructure.services.job_search_service import JobSearchService
from src.domains.job.application.dtos.job_dto import JobSearchRequestDTO


class TestJobSearchService:
    """Test cases for JobSearchService."""

    def setup_method(self):
        """Set up test fixtures."""
        self.service = JobSearchService()

    def test_init(self):
        """Test service initialization."""
        assert self.service.supported_sites == ['indeed', 'linkedin', 'glassdoor', 'monster']

    def test_convert_date_filter(self):
        """Test date filter conversion."""
        assert self.service._convert_date_filter("today") == 24
        assert self.service._convert_date_filter("3days") == 72
        assert self.service._convert_date_filter("week") == 168
        assert self.service._convert_date_filter("month") == 720
        assert self.service._convert_date_filter("invalid") is None
        assert self.service._convert_date_filter(None) is None

    def test_safe_get_with_valid_value(self):
        """Test safe_get with valid value."""
        row = {"title": "Software Engineer", "company": "Tech Corp"}
        
        assert self.service._safe_get(row, "title") == "Software Engineer"
        assert self.service._safe_get(row, "company") == "Tech Corp"

    def test_safe_get_with_default(self):
        """Test safe_get with missing key and default value."""
        row = {"title": "Software Engineer"}
        
        assert self.service._safe_get(row, "missing_key", "default") == "default"
        assert self.service._safe_get(row, "missing_key") is None

    @patch('pandas.isna')
    def test_safe_get_with_nan_value(self, mock_isna):
        """Test safe_get with NaN value."""
        mock_isna.return_value = True
        row = {"salary": float('nan')}
        
        result = self.service._safe_get(row, "salary", "default")
        assert result == "default"
        mock_isna.assert_called_once()

    def create_mock_job_dataframe(self):
        """Create a mock job DataFrame for testing."""
        data = {
            'title': ['Software Engineer', 'Data Scientist'],
            'company': ['Tech Corp', 'Data Inc'],
            'location': ['San Francisco, CA, US', 'New York, NY, US'],
            'description': [
                'Build scalable web applications using Python and React',
                'Analyze data and build machine learning models'
            ],
            'site': ['indeed', 'indeed'],
            'job_url': ['https://indeed.com/job1', 'https://indeed.com/job2'],
            'date_posted': ['2024-01-15', '2024-01-14'],
            'job_type': ['full_time', 'full_time'],
            'min_amount': [120000.0, 130000.0],
            'max_amount': [150000.0, 160000.0],
            'interval': ['yearly', 'yearly'],
            'is_remote': [True, False]
        }
        return pd.DataFrame(data)

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    @pytest.mark.asyncio
    async def test_search_jobs_success(self, mock_scrape_jobs):
        """Test successful job search."""
        # Arrange
        mock_df = self.create_mock_job_dataframe()
        mock_scrape_jobs.return_value = mock_df
        
        request = JobSearchRequestDTO(
            query="software engineer",
            location="San Francisco",
            results_wanted=10
        )
        
        # Act
        response = await self.service.search_jobs(request)
        
        # Assert
        assert response.total_found == 2  # Both jobs should match software engineering filter
        assert len(response.jobs) == 2
        assert response.search_metadata["search_term"] == "software engineer"
        assert response.search_metadata["location"] == "San Francisco"
        assert response.search_metadata["raw_results"] == 2
        assert response.search_metadata["filtered_results"] == 2
        
        # Verify the first job
        job = response.jobs[0]
        assert job.title == "Software Engineer"
        assert job.company == "Tech Corp"
        assert job.location.city == "San Francisco"
        assert job.location.state == "CA"
        assert job.location.country == "US"
        assert job.is_remote is True
        assert job.salary.min_salary == 120000.0
        assert job.salary.max_salary == 150000.0

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    @pytest.mark.asyncio
    async def test_search_jobs_with_filters(self, mock_scrape_jobs):
        """Test job search with various filters."""
        mock_df = self.create_mock_job_dataframe()
        mock_scrape_jobs.return_value = mock_df
        
        request = JobSearchRequestDTO(
            query="python developer",
            location="Remote",
            job_type="full_time",
            is_remote=True,
            date_posted="week",
            results_wanted=50
        )
        
        await self.service.search_jobs(request)
        
        # Verify scrape_jobs was called with correct parameters
        mock_scrape_jobs.assert_called_once()
        call_args = mock_scrape_jobs.call_args[1]  # Get keyword arguments
        
        assert call_args['site_name'] == ['indeed']
        assert call_args['search_term'] == "python developer"
        assert call_args['location'] == "Remote"
        assert call_args['results_wanted'] == 50
        assert call_args['hours_old'] == 168  # week = 168 hours
        assert call_args['job_type'] == "full_time"
        assert call_args['is_remote'] is True

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    @pytest.mark.asyncio
    async def test_search_jobs_empty_results(self, mock_scrape_jobs):
        """Test job search with no results."""
        mock_scrape_jobs.return_value = pd.DataFrame()  # Empty dataframe
        
        request = JobSearchRequestDTO(query="nonexistent job")
        
        response = await self.service.search_jobs(request)
        
        assert response.total_found == 0
        assert len(response.jobs) == 0
        assert response.search_metadata["message"] == "No jobs found"

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    @pytest.mark.asyncio
    async def test_search_jobs_none_result(self, mock_scrape_jobs):
        """Test job search when scrape_jobs returns None."""
        mock_scrape_jobs.return_value = None
        
        request = JobSearchRequestDTO(query="software engineer")
        
        response = await self.service.search_jobs(request)
        
        assert response.total_found == 0
        assert len(response.jobs) == 0
        assert response.search_metadata["message"] == "No jobs found"

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    @pytest.mark.asyncio
    async def test_search_jobs_with_processing_errors(self, mock_scrape_jobs):
        """Test job search when some jobs fail to process."""
        # Create a dataframe with problematic data that will cause processing errors
        data = {
            'title': ['Valid Job', None, 'Another Valid Job'],  # None title should cause error
            'company': ['Tech Corp', 'Data Inc', 'Good Corp'],
            'location': ['San Francisco, CA', '', 'Austin, TX'],  # Empty location should cause error
            'description': ['Good description', 'software engineer role', 'python developer'],
            'site': ['indeed', 'indeed', 'indeed'],
            'job_url': ['https://valid.com', 'https://invalid.com', 'https://good.com'],
            'date_posted': ['2024-01-15', '2024-01-14', '2024-01-13'],
            'job_type': ['full_time', 'full_time', 'full_time'],
            'min_amount': [120000.0, 100000.0, 90000.0],
            'max_amount': [150000.0, 130000.0, 110000.0],
            'interval': ['yearly', 'yearly', 'yearly'],
            'is_remote': [True, False, True]
        }
        mock_df = pd.DataFrame(data)
        mock_scrape_jobs.return_value = mock_df
        
        request = JobSearchRequestDTO(query="software engineer")
        
        response = await self.service.search_jobs(request)
        
        # Should process successfully even with some errors
        assert response.total_found > 0
        assert len(response.jobs) > 0
        assert response.search_metadata["raw_results"] == 3

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    @pytest.mark.asyncio
    async def test_search_jobs_scraping_exception(self, mock_scrape_jobs):
        """Test job search when scraping throws an exception."""
        mock_scrape_jobs.side_effect = Exception("Scraping failed")
        
        request = JobSearchRequestDTO(query="software engineer")
        
        with pytest.raises(Exception, match="Job search failed: Scraping failed"):
            await self.service.search_jobs(request)

    def test_convert_to_job_aggregate_complete_data(self):
        """Test converting complete job row to aggregate."""
        row = {
            'title': 'Senior Python Developer',
            'company': 'Tech Startup',
            'location': 'Seattle, WA, US',
            'description': 'Build amazing Python applications',
            'site': 'indeed',
            'job_url': 'https://indeed.com/job/123',
            'date_posted': '2024-01-15T10:00:00Z',
            'job_type': 'full_time',
            'min_amount': 110000.0,
            'max_amount': 140000.0,
            'interval': 'yearly',
            'is_remote': True
        }
        
        with patch.object(self.service, '_safe_get', side_effect=lambda r, k, d=None: r.get(k, d)):
            job = self.service._convert_to_job_aggregate(row)
        
        assert job.title == 'Senior Python Developer'
        assert job.company == 'Tech Startup'
        assert job.location.city == 'Seattle'
        assert job.location.state == 'WA'
        assert job.description == 'Build amazing Python applications'
        assert job.source == 'indeed'
        assert job.external_url == 'https://indeed.com/job/123'
        assert job.job_type == 'Full Time'
        assert job.salary.min_salary == 110000.0
        assert job.salary.max_salary == 140000.0
        assert job.is_remote is True

    def test_convert_to_job_aggregate_minimal_data(self):
        """Test converting minimal job row to aggregate."""
        row = {
            'title': 'Developer',
            'company': 'Company',
            'location': 'City',
            'description': 'Job description',
            'site': 'indeed',
            'job_url': 'https://example.com'
        }
        
        with patch.object(self.service, '_safe_get', side_effect=lambda r, k, d=None: r.get(k, d)):
            job = self.service._convert_to_job_aggregate(row)
        
        assert job.title == 'Developer'
        assert job.company == 'Company'
        assert job.location.city == 'City'
        assert job.location.state is None
        assert job.salary is None
        assert job.job_type is None
        assert job.is_remote is False

    def test_convert_to_job_aggregate_with_nan_values(self):
        """Test converting job row with NaN values."""
        row = {
            'title': 'Software Engineer',
            'company': 'Tech Corp',
            'location': 'San Francisco, CA',
            'description': 'Software development role',
            'site': 'indeed',
            'job_url': 'https://example.com',
            'min_amount': float('nan'),  # NaN value
            'max_amount': 150000.0,
            'interval': 'yearly'
        }
        
        # Mock _safe_get to handle NaN values
        def mock_safe_get(r, k, d=None):
            value = r.get(k, d)
            if k in ['min_amount'] and pd.isna(value):
                return None
            return value
        
        with patch.object(self.service, '_safe_get', side_effect=mock_safe_get):
            job = self.service._convert_to_job_aggregate(row)
        
        assert job.salary.min_salary is None
        assert job.salary.max_salary == 150000.0

    def test_convert_to_dto(self):
        """Test converting JobAggregate to DTO."""
        from src.domains.job.domain.job_aggregate import JobAggregate, JobLocation, JobSalary
        from datetime import datetime
        from uuid import uuid4
        
        job_id = uuid4()
        location = JobLocation(city="Portland", state="OR")
        salary = JobSalary(min_salary=95000.0, max_salary=125000.0)
        created_at = datetime.now()
        date_posted = datetime.now()
        
        job_aggregate = JobAggregate(
            id=job_id,
            title="Full Stack Developer",
            company="Web Company",
            location=location,
            description="Build web applications",
            source="linkedin",
            external_url="https://linkedin.com/jobs/456",
            date_posted=date_posted,
            job_type="Contract",
            salary=salary,
            benefits=["Health", "Dental"],
            requirements=["JavaScript", "Python"],
            is_remote=True,
            created_at=created_at
        )
        
        dto = self.service._convert_to_dto(job_aggregate)
        
        assert dto.id == job_id
        assert dto.title == "Full Stack Developer"
        assert dto.company == "Web Company"
        assert dto.location.city == "Portland"
        assert dto.location.state == "OR"
        assert dto.description == "Build web applications"
        assert dto.source == "linkedin"
        assert dto.external_url == "https://linkedin.com/jobs/456"
        assert dto.date_posted == date_posted
        assert dto.job_type == "Contract"
        assert dto.salary.min_salary == 95000.0
        assert dto.salary.max_salary == 125000.0
        assert dto.benefits == ["Health", "Dental"]
        assert dto.requirements == ["JavaScript", "Python"]
        assert dto.is_remote is True
        assert dto.created_at == created_at

    def test_convert_to_dto_no_salary(self):
        """Test converting JobAggregate with no salary to DTO."""
        from src.domains.job.domain.job_aggregate import JobAggregate, JobLocation
        from datetime import datetime
        from uuid import uuid4
        
        job_id = uuid4()
        location = JobLocation(city="Denver", state="CO")
        
        job_aggregate = JobAggregate(
            id=job_id,
            title="Junior Developer",
            company="Startup Inc",
            location=location,
            description="Entry level position",
            source="indeed",
            external_url="https://indeed.com/job/789",
            date_posted=datetime.now(),
            created_at=datetime.now()
        )
        
        dto = self.service._convert_to_dto(job_aggregate)
        
        assert dto.salary is None
        assert dto.benefits == []
        assert dto.requirements == []
        assert dto.is_remote is False