"""Unit tests for JobAggregate domain model."""

import pytest
from datetime import datetime
from uuid import uuid4

from src.domains.job.domain.job_aggregate import JobAggregate, JobLocation, JobSalary


class TestJobLocation:
    """Test cases for JobLocation value object."""

    def test_create_job_location_with_city_only(self):
        """Test creating a job location with city only."""
        location = JobLocation(city="San Francisco")
        
        assert location.city == "San Francisco"
        assert location.state is None
        assert location.country == "US"

    def test_create_job_location_with_city_and_state(self):
        """Test creating a job location with city and state."""
        location = JobLocation(city="San Francisco", state="CA")
        
        assert location.city == "San Francisco"
        assert location.state == "CA"
        assert location.country == "US"

    def test_create_job_location_with_all_fields(self):
        """Test creating a job location with all fields."""
        location = JobLocation(city="Toronto", state="ON", country="CA")
        
        assert location.city == "Toronto"
        assert location.state == "ON"
        assert location.country == "CA"

    def test_job_location_string_representation_with_state(self):
        """Test string representation with state."""
        location = JobLocation(city="San Francisco", state="CA")
        
        assert str(location) == "San Francisco, CA, US"

    def test_job_location_string_representation_without_state(self):
        """Test string representation without state."""
        location = JobLocation(city="Remote")
        
        assert str(location) == "Remote, US"

    def test_job_location_validation_empty_city(self):
        """Test validation fails with empty city."""
        with pytest.raises(ValueError, match="City is required"):
            JobLocation(city="")

    def test_job_location_validation_whitespace_city(self):
        """Test validation fails with whitespace-only city."""
        with pytest.raises(ValueError, match="City is required"):
            JobLocation(city="   ")

    def test_job_location_validation_empty_country(self):
        """Test validation fails with empty country."""
        with pytest.raises(ValueError, match="Country is required"):
            JobLocation(city="San Francisco", country="")

    def test_job_location_equality(self):
        """Test equality comparison of job locations."""
        location1 = JobLocation(city="San Francisco", state="CA")
        location2 = JobLocation(city="San Francisco", state="CA")
        location3 = JobLocation(city="New York", state="NY")
        
        assert location1 == location2
        assert location1 != location3

    def test_job_location_immutability(self):
        """Test that job location is immutable after creation."""
        location = JobLocation(city="San Francisco", state="CA")
        
        with pytest.raises(AttributeError):
            location.city = "New York"


class TestJobSalary:
    """Test cases for JobSalary value object."""

    def test_create_job_salary_with_range(self):
        """Test creating a job salary with min and max."""
        salary = JobSalary(min_salary=100000.0, max_salary=150000.0)
        
        assert salary.min_salary == 100000.0
        assert salary.max_salary == 150000.0
        assert salary.currency == "USD"
        assert salary.interval == "yearly"

    def test_create_job_salary_min_only(self):
        """Test creating a job salary with minimum only."""
        salary = JobSalary(min_salary=80000.0)
        
        assert salary.min_salary == 80000.0
        assert salary.max_salary is None
        assert salary.currency == "USD"
        assert salary.interval == "yearly"

    def test_create_job_salary_max_only(self):
        """Test creating a job salary with maximum only."""
        salary = JobSalary(max_salary=120000.0)
        
        assert salary.min_salary is None
        assert salary.max_salary == 120000.0
        assert salary.currency == "USD"
        assert salary.interval == "yearly"

    def test_create_job_salary_custom_currency_interval(self):
        """Test creating a job salary with custom currency and interval."""
        salary = JobSalary(
            min_salary=50.0, 
            max_salary=75.0, 
            currency="EUR", 
            interval="hourly"
        )
        
        assert salary.min_salary == 50.0
        assert salary.max_salary == 75.0
        assert salary.currency == "EUR"
        assert salary.interval == "hourly"

    def test_job_salary_validation_negative_min(self):
        """Test validation fails with negative minimum salary."""
        with pytest.raises(ValueError, match="Minimum salary cannot be negative"):
            JobSalary(min_salary=-1000.0)

    def test_job_salary_validation_negative_max(self):
        """Test validation fails with negative maximum salary."""
        with pytest.raises(ValueError, match="Maximum salary cannot be negative"):
            JobSalary(max_salary=-5000.0)

    def test_job_salary_validation_min_greater_than_max(self):
        """Test validation fails when min > max."""
        with pytest.raises(ValueError, match="Minimum salary cannot be greater than maximum salary"):
            JobSalary(min_salary=150000.0, max_salary=100000.0)

    def test_job_salary_string_representation_range(self):
        """Test string representation with salary range."""
        salary = JobSalary(min_salary=100000.0, max_salary=150000.0)
        
        assert str(salary) == "USD 100,000 - 150,000 yearly"

    def test_job_salary_string_representation_min_only(self):
        """Test string representation with minimum only."""
        salary = JobSalary(min_salary=80000.0)
        
        assert str(salary) == "USD 80,000+ yearly"

    def test_job_salary_string_representation_max_only(self):
        """Test string representation with maximum only."""
        salary = JobSalary(max_salary=120000.0)
        
        assert str(salary) == "Up to USD 120,000 yearly"

    def test_job_salary_string_representation_no_salary(self):
        """Test string representation with no salary data."""
        salary = JobSalary()
        
        assert str(salary) == "Salary not specified"

    def test_job_salary_equality(self):
        """Test equality comparison of job salaries."""
        salary1 = JobSalary(min_salary=100000.0, max_salary=150000.0)
        salary2 = JobSalary(min_salary=100000.0, max_salary=150000.0)
        salary3 = JobSalary(min_salary=80000.0, max_salary=120000.0)
        
        assert salary1 == salary2
        assert salary1 != salary3


class TestJobAggregate:
    """Test cases for JobAggregate domain model."""

    def test_create_job_aggregate(self):
        """Test creating a job aggregate."""
        job_id = uuid4()
        location = JobLocation(city="San Francisco", state="CA")
        salary = JobSalary(min_salary=120000.0, max_salary=180000.0)
        date_posted = datetime.now()
        created_at = datetime.now()
        
        job = JobAggregate(
            id=job_id,
            title="Senior Software Engineer",
            company="Tech Corp",
            location=location,
            description="Build amazing software",
            source="indeed",
            external_url="https://example.com/job/123",
            date_posted=date_posted,
            job_type="Full Time",
            salary=salary,
            benefits=["Health Insurance", "401k"],
            requirements=["Python", "React"],
            is_remote=True,
            created_at=created_at
        )
        
        assert job.id == job_id
        assert job.title == "Senior Software Engineer"
        assert job.company == "Tech Corp"
        assert job.location == location
        assert job.description == "Build amazing software"
        assert job.source == "indeed"
        assert job.external_url == "https://example.com/job/123"
        assert job.date_posted == date_posted
        assert job.job_type == "Full Time"
        assert job.salary == salary
        assert job.benefits == ["Health Insurance", "401k"]
        assert job.requirements == ["Python", "React"]
        assert job.is_remote is True
        assert job.created_at == created_at

    def test_create_from_external(self):
        """Test creating job aggregate from external data."""
        location = JobLocation(city="Seattle", state="WA")
        salary = JobSalary(min_salary=100000.0, max_salary=140000.0)
        date_posted = datetime.now()
        
        job = JobAggregate.create_from_external(
            title="Python Developer",
            company="StartupCo",
            location=location,
            description="Join our team",
            source="linkedin",
            external_url="https://linkedin.com/jobs/456",
            date_posted=date_posted,
            job_type="Contract",
            salary=salary,
            benefits=["Flexible Hours"],
            requirements=["Python", "Django"],
            is_remote=False
        )
        
        assert job.id is not None  # UUID should be auto-generated
        assert job.title == "Python Developer"
        assert job.company == "StartupCo"
        assert job.location == location
        assert job.description == "Join our team"
        assert job.source == "linkedin"
        assert job.external_url == "https://linkedin.com/jobs/456"
        assert job.date_posted == date_posted
        assert job.job_type == "Contract"
        assert job.salary == salary
        assert job.benefits == ["Flexible Hours"]
        assert job.requirements == ["Python", "Django"]
        assert job.is_remote is False
        assert job.created_at is not None

    def test_is_software_engineering_role_true_cases(self):
        """Test software engineering role detection for positive cases."""
        location = JobLocation(city="Austin", state="TX")
        date_posted = datetime.now()
        
        test_cases = [
            ("Software Engineer", "Build scalable systems"),
            ("Senior Developer", "Work with React and Node.js"),
            ("Python Programmer", "Backend development role"),
            ("Data Engineer", "ETL pipelines and data processing"),
            ("Machine Learning Engineer", "AI model development"),
            ("Full Stack Developer", "Frontend and backend development"),
            ("DevOps Engineer", "CI/CD and infrastructure"),
            ("QA Engineer", "Test automation and quality assurance"),
            ("Mobile Developer", "iOS and Android applications"),
            ("Web Developer", "Frontend web applications")
        ]
        
        for title, description in test_cases:
            job = JobAggregate.create_from_external(
                title=title,
                company="Tech Corp",
                location=location,
                description=description,
                source="indeed",
                external_url="https://example.com",
                date_posted=date_posted
            )
            
            assert job.is_software_engineering_role(), f"Failed for title: {title}, description: {description}"

    def test_is_software_engineering_role_false_cases(self):
        """Test software engineering role detection for negative cases."""
        location = JobLocation(city="Austin", state="TX")
        date_posted = datetime.now()
        
        test_cases = [
            ("Sales Manager", "Manage sales team and drive revenue"),
            ("Marketing Coordinator", "Plan marketing campaigns"),
            ("HR Specialist", "Recruit and onboard employees"),
            ("Accountant", "Manage financial records and taxes"),
            ("Project Manager", "Oversee project timelines and deliverables")
        ]
        
        for title, description in test_cases:
            job = JobAggregate.create_from_external(
                title=title,
                company="Business Corp",
                location=location,
                description=description,
                source="indeed",
                external_url="https://example.com",
                date_posted=date_posted
            )
            
            assert not job.is_software_engineering_role(), f"Failed for title: {title}, description: {description}"

    def test_calculate_relevance_score(self):
        """Test relevance score calculation."""
        location = JobLocation(city="Denver", state="CO")
        date_posted = datetime.now()
        
        job = JobAggregate.create_from_external(
            title="Senior Python Developer",
            company="Tech Corp",
            location=location,
            description="We are looking for a Python developer with React experience to join our Django team",
            source="indeed",
            external_url="https://example.com",
            date_posted=date_posted
        )
        
        # Test with matching keywords
        keywords = ["python", "react", "django"]
        score = job.calculate_relevance_score(keywords)
        assert score > 0.8  # Should have high relevance
        
        # Test with partial matching keywords
        keywords = ["python", "angular", "vue"]
        score = job.calculate_relevance_score(keywords)
        assert 0.2 < score < 0.5  # Should have medium relevance
        
        # Test with non-matching keywords
        keywords = ["java", "spring", "hibernate"]
        score = job.calculate_relevance_score(keywords)
        assert score == 0.0  # Should have no relevance
        
        # Test with empty keywords
        score = job.calculate_relevance_score([])
        assert score == 0.0

    def test_calculate_relevance_score_title_weight(self):
        """Test that title matches are weighted more than description matches."""
        location = JobLocation(city="Boston", state="MA")
        date_posted = datetime.now()
        
        job = JobAggregate.create_from_external(
            title="Python Developer",
            company="Tech Corp",
            location=location,
            description="Work with various technologies",
            source="indeed",
            external_url="https://example.com",
            date_posted=date_posted
        )
        
        keywords = ["python"]
        score = job.calculate_relevance_score(keywords)
        assert score == 1.0  # Perfect match in title should give full score
        
        # Compare with description-only match
        job2 = JobAggregate.create_from_external(
            title="Software Developer",
            company="Tech Corp",
            location=location,
            description="Experience with Python required",
            source="indeed",
            external_url="https://example.com",
            date_posted=date_posted
        )
        
        score2 = job2.calculate_relevance_score(keywords)
        assert score > score2  # Title match should have higher score than description match