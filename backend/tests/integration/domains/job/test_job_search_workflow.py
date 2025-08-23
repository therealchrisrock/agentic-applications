"""End-to-end integration tests for job search workflow."""

import pytest
from unittest.mock import patch, Mock
import pandas as pd
from datetime import datetime

from src.domains.job.infrastructure.services.job_search_service import JobSearchService
from src.domains.job.application.handlers.job_search_handler import JobSearchHandler
from src.domains.job.application.queries.job_search_query import JobSearchQuery
from src.domains.job.application.dtos.job_dto import JobSearchRequestDTO


class TestJobSearchWorkflow:
    """End-to-end tests for the complete job search workflow."""

    def setup_method(self):
        """Set up test fixtures."""
        self.service = JobSearchService()
        self.handler = JobSearchHandler(self.service)

    def create_realistic_job_dataframe(self):
        """Create a realistic job DataFrame for testing."""
        data = {
            'title': [
                'Senior Software Engineer',
                'Python Backend Developer', 
                'Full Stack Engineer',
                'Data Engineer',
                'DevOps Engineer',
                'Marketing Manager',  # Non-tech role to test filtering
                'Frontend React Developer',
                'Machine Learning Engineer'
            ],
            'company': [
                'Google',
                'Netflix',
                'Airbnb', 
                'Uber',
                'Facebook',
                'Marketing Co',
                'Spotify',
                'OpenAI'
            ],
            'location': [
                'Mountain View, CA, US',
                'Los Gatos, CA, US',
                'San Francisco, CA, US',
                'San Francisco, CA, US',
                'Menlo Park, CA, US',
                'New York, NY, US',
                'New York, NY, US',
                'San Francisco, CA, US'
            ],
            'description': [
                'Build scalable distributed systems using Java, Python, and Go. '
                'Lead a team of engineers and architect solutions for billions of users.',
                
                'Develop high-performance APIs using Python, Django, and PostgreSQL. '
                'Work with microservices architecture and implement CI/CD pipelines.',
                
                'Build end-to-end web applications using React, Node.js, and Python. '
                'Collaborate with designers and product managers to create user experiences.',
                
                'Design and maintain data pipelines using Apache Spark, Kafka, and Airflow. '
                'Work with large-scale data processing and machine learning workflows.',
                
                'Manage cloud infrastructure on AWS, implement monitoring and alerting. '
                'Automate deployments and ensure system reliability and scalability.',
                
                'Plan and execute marketing campaigns, manage brand partnerships. '
                'Analyze market trends and develop go-to-market strategies.',
                
                'Build responsive user interfaces using React, TypeScript, and CSS. '
                'Implement modern web standards and optimize for performance.',
                
                'Develop ML models for natural language processing and computer vision. '
                'Deploy models to production and implement MLOps best practices.'
            ],
            'site': ['indeed'] * 8,
            'job_url': [f'https://indeed.com/job/{i}' for i in range(1, 9)],
            'date_posted': [
                '2024-01-20', '2024-01-19', '2024-01-18', '2024-01-17',
                '2024-01-16', '2024-01-15', '2024-01-14', '2024-01-13'
            ],
            'job_type': ['full_time'] * 8,
            'min_amount': [
                180000.0, 140000.0, 130000.0, 150000.0,
                160000.0, 80000.0, 120000.0, 200000.0
            ],
            'max_amount': [
                250000.0, 180000.0, 170000.0, 190000.0,
                200000.0, 120000.0, 160000.0, 300000.0
            ],
            'interval': ['yearly'] * 8,
            'is_remote': [False, True, False, False, True, False, True, False]
        }
        return pd.DataFrame(data)

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    @pytest.mark.asyncio
    async def test_complete_job_search_workflow(self, mock_scrape_jobs):
        """Test the complete job search workflow from query to response."""
        # Arrange
        mock_scrape_jobs.return_value = self.create_realistic_job_dataframe()
        
        query = JobSearchQuery(
            query="software engineer",
            location="San Francisco, CA",
            job_type="full_time",
            results_wanted=10
        )
        
        # Act - Execute the complete workflow
        response = await self.handler.handle(query)
        
        # Assert - Verify the response
        assert response is not None
        assert response.total_found > 0
        assert len(response.jobs) > 0
        
        # Verify that non-tech jobs are filtered out
        tech_jobs = [job for job in response.jobs 
                    if 'marketing' not in job.title.lower()]
        assert len(tech_jobs) == len(response.jobs)  # All returned jobs should be tech jobs
        
        # Verify job data quality
        for job in response.jobs:
            assert job.id is not None
            assert job.title is not None and len(job.title) > 0
            assert job.company is not None and len(job.company) > 0
            assert job.location is not None
            assert job.location.city is not None
            assert job.description is not None and len(job.description) > 0
            assert job.source == "indeed"
            assert job.external_url is not None
            assert job.date_posted is not None
            assert job.created_at is not None
            
        # Verify search metadata
        metadata = response.search_metadata
        assert metadata["search_term"] == "software engineer"
        assert metadata["location"] == "San Francisco, CA"
        assert "raw_results" in metadata
        assert "filtered_results" in metadata
        assert metadata["filtered_results"] <= metadata["raw_results"]

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    @pytest.mark.asyncio
    async def test_job_search_with_salary_filtering(self, mock_scrape_jobs):
        """Test job search workflow with salary information."""
        mock_scrape_jobs.return_value = self.create_realistic_job_dataframe()
        
        query = JobSearchQuery(
            query="python developer",
            salary_min=150000,
            results_wanted=5
        )
        
        response = await self.handler.handle(query)
        
        # Verify salary information is properly processed
        high_salary_jobs = [job for job in response.jobs 
                           if job.salary and job.salary.min_salary and job.salary.min_salary >= 150000]
        
        # Should have some high-salary jobs in the results
        assert len(high_salary_jobs) > 0
        
        # Verify salary structure
        for job in response.jobs:
            if job.salary:
                assert job.salary.currency == "USD"
                assert job.salary.interval == "yearly"
                if job.salary.min_salary and job.salary.max_salary:
                    assert job.salary.min_salary <= job.salary.max_salary

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    @pytest.mark.asyncio
    async def test_remote_job_filtering_workflow(self, mock_scrape_jobs):
        """Test job search workflow with remote job filtering."""
        mock_scrape_jobs.return_value = self.create_realistic_job_dataframe()
        
        query = JobSearchQuery(
            query="developer",
            is_remote=True,
            results_wanted=10
        )
        
        response = await self.handler.handle(query)
        
        # Verify that remote jobs are included
        remote_jobs = [job for job in response.jobs if job.is_remote]
        assert len(remote_jobs) > 0
        
        # All jobs should be properly categorized for remote work
        for job in response.jobs:
            assert isinstance(job.is_remote, bool)

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    @pytest.mark.asyncio
    async def test_location_parsing_workflow(self, mock_scrape_jobs):
        """Test that location parsing works correctly in the workflow."""
        mock_scrape_jobs.return_value = self.create_realistic_job_dataframe()
        
        query = JobSearchQuery(query="engineer", results_wanted=5)
        response = await self.handler.handle(query)
        
        # Verify location parsing
        for job in response.jobs:
            assert job.location.city is not None
            assert len(job.location.city) > 0
            
            # Check that California jobs have state parsed correctly
            if 'CA' in job.external_url or 'california' in job.description.lower():
                # Most of our test jobs are in CA
                ca_jobs = [job for job in response.jobs 
                          if job.location.state == "CA"]
                assert len(ca_jobs) > 0

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    @pytest.mark.asyncio
    async def test_error_resilience_workflow(self, mock_scrape_jobs):
        """Test that the workflow is resilient to data quality issues."""
        # Create dataframe with some problematic data
        problematic_data = {
            'title': [
                'Good Software Engineer Job',
                None,  # Missing title
                'Another Good Job',
                ''  # Empty title
            ],
            'company': ['Good Corp', 'Bad Corp', 'Another Corp', 'Empty Corp'],
            'location': [
                'San Francisco, CA, US',
                '',  # Empty location
                'Valid City, State',
                'Single Word'  # Unusual format
            ],
            'description': [
                'Good job description with software engineer keywords',
                'Bad job description',
                'Another good software development role',
                'Empty description job'
            ],
            'site': ['indeed'] * 4,
            'job_url': ['https://indeed.com/job/1', 'https://indeed.com/job/2', 
                       'https://indeed.com/job/3', 'https://indeed.com/job/4'],
            'date_posted': ['2024-01-15'] * 4,
            'job_type': ['full_time'] * 4,
            'min_amount': [100000.0, float('nan'), 120000.0, None],  # Mixed types
            'max_amount': [150000.0, 140000.0, float('nan'), 160000.0],
            'interval': ['yearly'] * 4,
            'is_remote': [True, False, True, False]
        }
        
        mock_scrape_jobs.return_value = pd.DataFrame(problematic_data)
        
        query = JobSearchQuery(query="software engineer")
        response = await self.handler.handle(query)
        
        # Should handle errors gracefully and return valid jobs
        assert response is not None
        assert isinstance(response.jobs, list)
        assert isinstance(response.total_found, int)
        assert response.total_found >= 0
        
        # Valid jobs should still be processed correctly
        for job in response.jobs:
            assert job.title is not None and len(job.title.strip()) > 0
            assert job.company is not None and len(job.company.strip()) > 0
            assert job.location.city is not None and len(job.location.city.strip()) > 0

    @patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs')
    @pytest.mark.asyncio
    async def test_software_role_detection_accuracy(self, mock_scrape_jobs):
        """Test the accuracy of software engineering role detection."""
        # Create mix of tech and non-tech jobs
        mixed_jobs_data = {
            'title': [
                'Senior Software Engineer',     # Tech - should include
                'Sales Manager',                # Non-tech - should exclude  
                'Python Developer',             # Tech - should include
                'Marketing Specialist',         # Non-tech - should exclude
                'Data Scientist',              # Tech - should include
                'HR Coordinator',              # Non-tech - should exclude
                'DevOps Engineer',             # Tech - should include
                'Account Manager'              # Non-tech - should exclude
            ],
            'company': ['Company'] * 8,
            'location': ['City, State, US'] * 8,
            'description': [
                'Build scalable software systems',
                'Manage sales team and drive revenue',
                'Develop applications using Python',
                'Plan marketing campaigns',
                'Analyze data and build ML models', 
                'Recruit and onboard employees',
                'Manage infrastructure and deployments',
                'Manage client relationships'
            ],
            'site': ['indeed'] * 8,
            'job_url': [f'https://indeed.com/job/{i}' for i in range(8)],
            'date_posted': ['2024-01-15'] * 8,
            'job_type': ['full_time'] * 8,
            'min_amount': [100000.0] * 8,
            'max_amount': [150000.0] * 8,
            'interval': ['yearly'] * 8,
            'is_remote': [False] * 8
        }
        
        mock_scrape_jobs.return_value = pd.DataFrame(mixed_jobs_data)
        
        query = JobSearchQuery(query="software engineer")
        response = await self.handler.handle(query)
        
        # Should filter out non-tech jobs
        assert response.search_metadata["raw_results"] == 8
        assert response.search_metadata["filtered_results"] < 8
        
        # All returned jobs should be tech-related
        tech_keywords = [
            'software', 'engineer', 'developer', 'python', 
            'data scientist', 'devops', 'programmer'
        ]
        
        for job in response.jobs:
            title_lower = job.title.lower()
            desc_lower = job.description.lower()
            is_tech = any(keyword in title_lower or keyword in desc_lower 
                         for keyword in tech_keywords)
            assert is_tech, f"Non-tech job found: {job.title}"
        
        # Should have at least 4 tech jobs (from our 8 total)
        assert len(response.jobs) >= 4

    @pytest.mark.asyncio
    async def test_service_integration_without_mocking(self):
        """Test service behavior without external API mocking."""
        # This test checks the service behavior when no external data is available
        with patch('src.domains.job.infrastructure.services.job_search_service.scrape_jobs') as mock_scrape:
            mock_scrape.return_value = pd.DataFrame()  # Empty result
            
            query = JobSearchQuery(query="test job")
            response = await self.handler.handle(query)
            
            assert response.total_found == 0
            assert len(response.jobs) == 0
            assert "message" in response.search_metadata