"""Integration tests for job search API endpoints."""

import pytest
from unittest.mock import patch, Mock
from fastapi.testclient import TestClient
import pandas as pd
from datetime import datetime

from src.api.main import app


class TestJobSearchEndpoint:
    """Test cases for job search API endpoint."""

    def setup_method(self):
        """Set up test fixtures."""
        self.client = TestClient(app)
        self.auth_token = self._get_test_token()

    def _get_test_token(self):
        """Get a test authentication token."""
        response = self.client.post(
            "/api/v1/auth/token",
            json={"user_id": "test-user-123", "email": "test@example.com"}
        )
        return response.json()["access_token"]

    def _create_mock_job_dataframe(self):
        """Create a mock job DataFrame for testing."""
        data = {
            'title': [
                'Senior Software Engineer',
                'Python Developer',
                'Data Scientist'
            ],
            'company': ['Tech Corp', 'Startup Inc', 'Data Co'],
            'location': [
                'San Francisco, CA, US',
                'Remote, US',
                'New York, NY, US'
            ],
            'description': [
                'Build scalable web applications using Python and React. '
                'Experience with microservices and cloud platforms required.',
                'Develop backend APIs using Python, Django, and PostgreSQL. '
                'Remote-first company with flexible working hours.',
                'Analyze large datasets and build machine learning models. '
                'Experience with Python, pandas, and scikit-learn required.'
            ],
            'site': ['indeed', 'indeed', 'linkedin'],
            'job_url': [
                'https://indeed.com/job/123',
                'https://indeed.com/job/456',
                'https://linkedin.com/jobs/789'
            ],
            'date_posted': ['2024-01-15', '2024-01-14', '2024-01-13'],
            'job_type': ['full_time', 'full_time', 'full_time'],
            'min_amount': [140000.0, 90000.0, 130000.0],
            'max_amount': [180000.0, 120000.0, 160000.0],
            'interval': ['yearly', 'yearly', 'yearly'],
            'is_remote': [False, True, False]
        }
        return pd.DataFrame(data)

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    def test_search_jobs_success(self, mock_scrape_jobs):
        """Test successful job search."""
        # Arrange
        mock_scrape_jobs.return_value = self._create_mock_job_dataframe()
        
        # Act
        response = self.client.get(
            "/api/v1/jobs/search?q=software+engineer&location=San+Francisco&results_wanted=10",
            headers={"Authorization": f"Bearer {self.auth_token}"}
        )
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        
        assert "jobs" in data
        assert "total_found" in data
        assert "search_metadata" in data
        
        assert data["total_found"] >= 1
        assert len(data["jobs"]) >= 1
        
        # Verify job structure
        job = data["jobs"][0]
        required_fields = [
            "id", "title", "company", "location", "description",
            "source", "external_url", "date_posted", "created_at"
        ]
        for field in required_fields:
            assert field in job
        
        # Verify location structure
        assert "city" in job["location"]
        assert "country" in job["location"]
        
        # Verify search metadata
        metadata = data["search_metadata"]
        assert metadata["search_term"] == "software engineer"
        assert metadata["location"] == "San Francisco"

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    def test_search_jobs_with_filters(self, mock_scrape_jobs):
        """Test job search with various filters."""
        mock_scrape_jobs.return_value = self._create_mock_job_dataframe()
        
        response = self.client.get(
            "/api/v1/jobs/search?"
            "q=python+developer&"
            "location=Remote&"
            "job_type=full_time&"
            "is_remote=true&"
            "salary_min=100000&"
            "date_posted=week&"
            "results_wanted=25&"
            "easy_apply=true",
            headers={"Authorization": f"Bearer {self.auth_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Verify the search was processed
        assert data["search_metadata"]["search_term"] == "python developer"
        assert data["search_metadata"]["location"] == "Remote"

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    def test_search_jobs_with_remote_filter(self, mock_scrape_jobs):
        """Test job search with remote filter."""
        mock_scrape_jobs.return_value = self._create_mock_job_dataframe()
        
        response = self.client.get(
            "/api/v1/jobs/search?q=developer&is_remote=true",
            headers={"Authorization": f"Bearer {self.auth_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Check that remote jobs are included in results
        remote_jobs = [job for job in data["jobs"] if job["is_remote"]]
        assert len(remote_jobs) >= 1

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    def test_search_jobs_with_salary_info(self, mock_scrape_jobs):
        """Test job search returns salary information."""
        mock_scrape_jobs.return_value = self._create_mock_job_dataframe()
        
        response = self.client.get(
            "/api/v1/jobs/search?q=senior+engineer",
            headers={"Authorization": f"Bearer {self.auth_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Find jobs with salary info
        jobs_with_salary = [job for job in data["jobs"] if job["salary"] is not None]
        assert len(jobs_with_salary) >= 1
        
        # Verify salary structure
        salary = jobs_with_salary[0]["salary"]
        assert "min_salary" in salary or "max_salary" in salary
        assert "currency" in salary
        assert "interval" in salary

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    def test_search_jobs_empty_results(self, mock_scrape_jobs):
        """Test job search with no results."""
        mock_scrape_jobs.return_value = pd.DataFrame()  # Empty dataframe
        
        response = self.client.get(
            "/api/v1/jobs/search?q=nonexistent+job",
            headers={"Authorization": f"Bearer {self.auth_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["total_found"] == 0
        assert len(data["jobs"]) == 0
        assert "message" in data["search_metadata"]

    def test_search_jobs_without_authentication(self):
        """Test job search without authentication token."""
        response = self.client.get("/api/v1/jobs/search?q=software+engineer")
        
        assert response.status_code == 401

    def test_search_jobs_with_invalid_token(self):
        """Test job search with invalid authentication token."""
        response = self.client.get(
            "/api/v1/jobs/search?q=software+engineer",
            headers={"Authorization": "Bearer invalid-token"}
        )
        
        assert response.status_code == 401

    def test_search_jobs_with_default_parameters(self):
        """Test job search with default parameters."""
        with patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs') as mock_scrape:
            mock_scrape.return_value = self._create_mock_job_dataframe()
            
            response = self.client.get(
                "/api/v1/jobs/search",  # No query parameters
                headers={"Authorization": f"Bearer {self.auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Should use default query "software engineer"
            assert data["search_metadata"]["search_term"] == "software engineer"

    def test_search_jobs_with_results_limit(self):
        """Test job search with results limit."""
        with patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs') as mock_scrape:
            mock_scrape.return_value = self._create_mock_job_dataframe()
            
            response = self.client.get(
                "/api/v1/jobs/search?q=developer&results_wanted=1000",
                headers={"Authorization": f"Bearer {self.auth_token}"}
            )
            
            assert response.status_code == 200
            # Should not fail even with large results_wanted

    def test_search_jobs_with_invalid_results_limit(self):
        """Test job search with results limit exceeding maximum."""
        response = self.client.get(
            "/api/v1/jobs/search?q=developer&results_wanted=2000",  # Exceeds max 1000
            headers={"Authorization": f"Bearer {self.auth_token}"}
        )
        
        assert response.status_code == 422  # Validation error

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    def test_search_jobs_service_error(self, mock_scrape_jobs):
        """Test job search when service encounters an error."""
        mock_scrape_jobs.side_effect = Exception("Service temporarily unavailable")
        
        response = self.client.get(
            "/api/v1/jobs/search?q=software+engineer",
            headers={"Authorization": f"Bearer {self.auth_token}"}
        )
        
        assert response.status_code == 500
        data = response.json()
        assert "detail" in data
        assert "Job search failed" in data["detail"]

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    def test_search_jobs_filters_software_roles(self, mock_scrape_jobs):
        """Test that job search properly filters for software engineering roles."""
        # Create dataframe with mixed job types
        data = {
            'title': [
                'Software Engineer',  # Should be included
                'Sales Manager',      # Should be filtered out
                'Python Developer',   # Should be included
                'Marketing Specialist' # Should be filtered out
            ],
            'company': ['Tech Corp', 'Sales Co', 'Dev Inc', 'Marketing LLC'],
            'location': ['SF, CA, US', 'NY, NY, US', 'LA, CA, US', 'Chicago, IL, US'],
            'description': [
                'Build software applications',
                'Manage sales team and drive revenue',
                'Develop web applications using Python',
                'Plan and execute marketing campaigns'
            ],
            'site': ['indeed'] * 4,
            'job_url': [f'https://indeed.com/job/{i}' for i in range(4)],
            'date_posted': ['2024-01-15'] * 4,
            'job_type': ['full_time'] * 4,
            'min_amount': [100000.0] * 4,
            'max_amount': [150000.0] * 4,
            'interval': ['yearly'] * 4,
            'is_remote': [False] * 4
        }
        
        mock_scrape_jobs.return_value = pd.DataFrame(data)
        
        response = self.client.get(
            "/api/v1/jobs/search?q=software+engineer",
            headers={"Authorization": f"Bearer {self.auth_token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # Should filter out non-tech roles
        assert data["search_metadata"]["raw_results"] == 4
        assert data["search_metadata"]["filtered_results"] < 4
        assert data["total_found"] < 4
        
        # All returned jobs should be software engineering roles
        for job in data["jobs"]:
            title_lower = job["title"].lower()
            desc_lower = job["description"].lower()
            is_tech_role = any(keyword in title_lower or keyword in desc_lower 
                             for keyword in ["software", "developer", "python", "engineer"])
            assert is_tech_role, f"Non-tech job found: {job['title']}"

    def test_search_jobs_response_schema_validation(self):
        """Test that job search response matches expected schema."""
        with patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs') as mock_scrape:
            mock_scrape.return_value = self._create_mock_job_dataframe()
            
            response = self.client.get(
                "/api/v1/jobs/search?q=engineer",
                headers={"Authorization": f"Bearer {self.auth_token}"}
            )
            
            assert response.status_code == 200
            data = response.json()
            
            # Validate top-level structure
            assert isinstance(data["jobs"], list)
            assert isinstance(data["total_found"], int)
            assert isinstance(data["search_metadata"], dict)
            
            # Validate individual job structure
            if data["jobs"]:
                job = data["jobs"][0]
                
                # Required string fields
                string_fields = ["id", "title", "company", "description", "source", "external_url"]
                for field in string_fields:
                    assert isinstance(job[field], str)
                
                # Date fields
                assert "date_posted" in job
                assert "created_at" in job
                
                # Location object
                location = job["location"]
                assert isinstance(location["city"], str)
                assert location["country"] is None or isinstance(location["country"], str)
                
                # Boolean field
                assert isinstance(job["is_remote"], bool)
                
                # List fields
                assert isinstance(job["benefits"], list)
                assert isinstance(job["requirements"], list)