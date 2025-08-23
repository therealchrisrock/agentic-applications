"""Unit tests for job DTOs."""

import pytest
from datetime import datetime
from uuid import uuid4
from pydantic import ValidationError

from src.domains.job.application.dtos.job_dto import (
    JobLocationDTO,
    JobSalaryDTO,
    JobDTO,
    JobSearchRequestDTO,
    JobSearchResponseDTO
)


class TestJobLocationDTO:
    """Test cases for JobLocationDTO."""

    def test_create_job_location_dto_minimal(self):
        """Test creating JobLocationDTO with minimal data."""
        location = JobLocationDTO(city="San Francisco")
        
        assert location.city == "San Francisco"
        assert location.state is None
        assert location.country == "US"

    def test_create_job_location_dto_complete(self):
        """Test creating JobLocationDTO with complete data."""
        location = JobLocationDTO(
            city="Toronto",
            state="ON",
            country="CA"
        )
        
        assert location.city == "Toronto"
        assert location.state == "ON"
        assert location.country == "CA"

    def test_job_location_dto_validation_empty_city(self):
        """Test validation error with empty city."""
        with pytest.raises(ValidationError):
            JobLocationDTO(city="")


class TestJobSalaryDTO:
    """Test cases for JobSalaryDTO."""

    def test_create_job_salary_dto_minimal(self):
        """Test creating JobSalaryDTO with minimal data."""
        salary = JobSalaryDTO()
        
        assert salary.min_salary is None
        assert salary.max_salary is None
        assert salary.currency == "USD"
        assert salary.interval == "yearly"

    def test_create_job_salary_dto_with_range(self):
        """Test creating JobSalaryDTO with salary range."""
        salary = JobSalaryDTO(
            min_salary=100000.0,
            max_salary=150000.0,
            currency="EUR",
            interval="hourly"
        )
        
        assert salary.min_salary == 100000.0
        assert salary.max_salary == 150000.0
        assert salary.currency == "EUR"
        assert salary.interval == "hourly"

    def test_job_salary_dto_min_only(self):
        """Test JobSalaryDTO with minimum only."""
        salary = JobSalaryDTO(min_salary=80000.0)
        
        assert salary.min_salary == 80000.0
        assert salary.max_salary is None

    def test_job_salary_dto_max_only(self):
        """Test JobSalaryDTO with maximum only."""
        salary = JobSalaryDTO(max_salary=120000.0)
        
        assert salary.min_salary is None
        assert salary.max_salary == 120000.0


class TestJobDTO:
    """Test cases for JobDTO."""

    def test_create_job_dto_complete(self):
        """Test creating JobDTO with complete data."""
        job_id = uuid4()
        location = JobLocationDTO(city="Seattle", state="WA")
        salary = JobSalaryDTO(min_salary=110000.0, max_salary=140000.0)
        created_at = datetime.now()
        date_posted = datetime.now()
        
        job = JobDTO(
            id=job_id,
            title="Senior Python Developer",
            company="Tech Startup",
            location=location,
            description="Build amazing Python applications",
            source="indeed",
            external_url="https://indeed.com/job/123",
            date_posted=date_posted,
            job_type="Full Time",
            salary=salary,
            benefits=["Health Insurance", "401k"],
            requirements=["Python", "Django"],
            is_remote=True,
            relevance_score=0.85,
            created_at=created_at
        )
        
        assert job.id == job_id
        assert job.title == "Senior Python Developer"
        assert job.company == "Tech Startup"
        assert job.location == location
        assert job.description == "Build amazing Python applications"
        assert job.source == "indeed"
        assert job.external_url == "https://indeed.com/job/123"
        assert job.date_posted == date_posted
        assert job.job_type == "Full Time"
        assert job.salary == salary
        assert job.benefits == ["Health Insurance", "401k"]
        assert job.requirements == ["Python", "Django"]
        assert job.is_remote is True
        assert job.relevance_score == 0.85
        assert job.created_at == created_at

    def test_create_job_dto_minimal(self):
        """Test creating JobDTO with minimal required data."""
        job_id = uuid4()
        location = JobLocationDTO(city="Austin")
        created_at = datetime.now()
        date_posted = datetime.now()
        
        job = JobDTO(
            id=job_id,
            title="Developer",
            company="Company",
            location=location,
            description="Job description",
            source="linkedin",
            external_url="https://linkedin.com/jobs/456",
            date_posted=date_posted,
            created_at=created_at
        )
        
        assert job.id == job_id
        assert job.title == "Developer"
        assert job.company == "Company"
        assert job.location == location
        assert job.description == "Job description"
        assert job.source == "linkedin"
        assert job.external_url == "https://linkedin.com/jobs/456"
        assert job.date_posted == date_posted
        assert job.job_type is None
        assert job.salary is None
        assert job.benefits == []
        assert job.requirements == []
        assert job.is_remote is False
        assert job.relevance_score is None
        assert job.created_at == created_at

    def test_job_dto_validation_required_fields(self):
        """Test JobDTO validation with missing required fields."""
        with pytest.raises(ValidationError):
            JobDTO()  # Missing all required fields

        with pytest.raises(ValidationError):
            JobDTO(id=uuid4())  # Missing title, company, etc.

    def test_job_dto_serialization(self):
        """Test JobDTO serialization to dictionary."""
        job_id = uuid4()
        location = JobLocationDTO(city="Portland", state="OR")
        created_at = datetime.now()
        date_posted = datetime.now()
        
        job = JobDTO(
            id=job_id,
            title="Full Stack Developer",
            company="Web Company",
            location=location,
            description="Build web apps",
            source="glassdoor",
            external_url="https://glassdoor.com/jobs/fullstack",
            date_posted=date_posted,
            created_at=created_at
        )
        
        job_dict = job.model_dump()
        
        assert job_dict["id"] == str(job_id)  # UUID serialized as string
        assert job_dict["title"] == "Full Stack Developer"
        assert job_dict["company"] == "Web Company"
        assert isinstance(job_dict["location"], dict)
        assert job_dict["location"]["city"] == "Portland"
        assert job_dict["location"]["state"] == "OR"


class TestJobSearchRequestDTO:
    """Test cases for JobSearchRequestDTO."""

    def test_create_job_search_request_dto_minimal(self):
        """Test creating JobSearchRequestDTO with minimal data."""
        request = JobSearchRequestDTO()
        
        assert request.query == "software engineer"
        assert request.location is None
        assert request.job_type is None
        assert request.is_remote is None
        assert request.salary_min is None
        assert request.date_posted is None
        assert request.results_wanted == 50
        assert request.easy_apply is None

    def test_create_job_search_request_dto_complete(self):
        """Test creating JobSearchRequestDTO with complete data."""
        request = JobSearchRequestDTO(
            query="python developer",
            location="San Francisco, CA",
            job_type="full_time",
            is_remote=True,
            salary_min=100000,
            date_posted="week",
            results_wanted=25,
            easy_apply=True
        )
        
        assert request.query == "python developer"
        assert request.location == "San Francisco, CA"
        assert request.job_type == "full_time"
        assert request.is_remote is True
        assert request.salary_min == 100000
        assert request.date_posted == "week"
        assert request.results_wanted == 25
        assert request.easy_apply is True

    def test_job_search_request_dto_validation(self):
        """Test JobSearchRequestDTO validation."""
        # Should allow valid job types
        valid_types = ["full_time", "part_time", "contract", "internship"]
        for job_type in valid_types:
            request = JobSearchRequestDTO(job_type=job_type)
            assert request.job_type == job_type

        # Should allow valid date filters
        valid_dates = ["today", "3days", "week", "month"]
        for date_filter in valid_dates:
            request = JobSearchRequestDTO(date_posted=date_filter)
            assert request.date_posted == date_filter


class TestJobSearchResponseDTO:
    """Test cases for JobSearchResponseDTO."""

    def test_create_job_search_response_dto_empty(self):
        """Test creating JobSearchResponseDTO with empty results."""
        response = JobSearchResponseDTO(
            jobs=[],
            total_found=0,
            search_metadata={"message": "No jobs found"}
        )
        
        assert response.jobs == []
        assert response.total_found == 0
        assert response.search_metadata == {"message": "No jobs found"}

    def test_create_job_search_response_dto_with_jobs(self):
        """Test creating JobSearchResponseDTO with job results."""
        job1 = JobDTO(
            id=uuid4(),
            title="Software Engineer",
            company="Tech Corp",
            location=JobLocationDTO(city="San Francisco", state="CA"),
            description="Build software",
            source="indeed",
            external_url="https://indeed.com/job/1",
            date_posted=datetime.now(),
            created_at=datetime.now()
        )
        
        job2 = JobDTO(
            id=uuid4(),
            title="Data Scientist",
            company="Data Inc",
            location=JobLocationDTO(city="New York", state="NY"),
            description="Analyze data",
            source="linkedin",
            external_url="https://linkedin.com/jobs/2",
            date_posted=datetime.now(),
            created_at=datetime.now()
        )
        
        metadata = {
            "search_term": "software engineer",
            "location": "San Francisco",
            "raw_results": 2,
            "filtered_results": 2
        }
        
        response = JobSearchResponseDTO(
            jobs=[job1, job2],
            total_found=2,
            search_metadata=metadata
        )
        
        assert len(response.jobs) == 2
        assert response.total_found == 2
        assert response.search_metadata == metadata
        assert response.jobs[0].title == "Software Engineer"
        assert response.jobs[1].title == "Data Scientist"

    def test_job_search_response_dto_serialization(self):
        """Test JobSearchResponseDTO serialization."""
        job = JobDTO(
            id=uuid4(),
            title="Developer",
            company="Company",
            location=JobLocationDTO(city="Austin"),
            description="Develop software",
            source="indeed",
            external_url="https://indeed.com/job/123",
            date_posted=datetime.now(),
            created_at=datetime.now()
        )
        
        response = JobSearchResponseDTO(
            jobs=[job],
            total_found=1,
            search_metadata={"search_term": "developer"}
        )
        
        response_dict = response.model_dump()
        
        assert isinstance(response_dict["jobs"], list)
        assert len(response_dict["jobs"]) == 1
        assert response_dict["total_found"] == 1
        assert isinstance(response_dict["search_metadata"], dict)
        
        # Check nested job serialization
        job_dict = response_dict["jobs"][0]
        assert job_dict["title"] == "Developer"
        assert isinstance(job_dict["location"], dict)

    def test_job_search_response_dto_validation(self):
        """Test JobSearchResponseDTO validation."""
        # Should validate that total_found matches jobs list
        job = JobDTO(
            id=uuid4(),
            title="Engineer",
            company="Corp",
            location=JobLocationDTO(city="City"),
            description="Engineering role",
            source="indeed",
            external_url="https://example.com",
            date_posted=datetime.now(),
            created_at=datetime.now()
        )
        
        # Valid case
        response = JobSearchResponseDTO(
            jobs=[job],
            total_found=1,
            search_metadata={}
        )
        assert response.total_found == 1
        assert len(response.jobs) == 1