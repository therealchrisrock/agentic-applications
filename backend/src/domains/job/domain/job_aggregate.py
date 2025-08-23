from datetime import datetime
from typing import Optional, List
from uuid import UUID, uuid4

from src.shared.domain.base_aggregate_root import BaseAggregateRoot
from src.shared.domain.value_object import ValueObject


class JobLocation(ValueObject):
    def __init__(self, city: str, state: Optional[str] = None, country: str = "US"):
        super().__init__(city=city, state=state, country=country)

    @property
    def city(self) -> str:
        return self._attributes["city"]

    @property
    def state(self) -> Optional[str]:
        return self._attributes["state"]

    @property
    def country(self) -> str:
        return self._attributes["country"]

    def _validate(self) -> None:
        """Validate the job location"""
        if not self._attributes["city"] or not self._attributes["city"].strip():
            raise ValueError("City is required")
        if not self._attributes["country"] or not self._attributes["country"].strip():
            raise ValueError("Country is required")

    def __str__(self) -> str:
        if self.state:
            return f"{self.city}, {self.state}, {self.country}"
        return f"{self.city}, {self.country}"


class JobSalary(ValueObject):
    def __init__(self, min_salary: Optional[float] = None, max_salary: Optional[float] = None, 
                 currency: str = "USD", interval: str = "yearly"):
        super().__init__(min_salary=min_salary, max_salary=max_salary, currency=currency, interval=interval)

    @property
    def min_salary(self) -> Optional[float]:
        return self._attributes["min_salary"]

    @property
    def max_salary(self) -> Optional[float]:
        return self._attributes["max_salary"]

    @property
    def currency(self) -> str:
        return self._attributes["currency"]

    @property
    def interval(self) -> str:
        return self._attributes["interval"]

    def _validate(self) -> None:
        """Validate the job salary"""
        if self._attributes["min_salary"] is not None and self._attributes["min_salary"] < 0:
            raise ValueError("Minimum salary cannot be negative")
        if self._attributes["max_salary"] is not None and self._attributes["max_salary"] < 0:
            raise ValueError("Maximum salary cannot be negative")
        if (self._attributes["min_salary"] is not None and 
            self._attributes["max_salary"] is not None and 
            self._attributes["min_salary"] > self._attributes["max_salary"]):
            raise ValueError("Minimum salary cannot be greater than maximum salary")

    def __str__(self) -> str:
        if self.min_salary and self.max_salary:
            return f"{self.currency} {self.min_salary:,.0f} - {self.max_salary:,.0f} {self.interval}"
        elif self.min_salary:
            return f"{self.currency} {self.min_salary:,.0f}+ {self.interval}"
        elif self.max_salary:
            return f"Up to {self.currency} {self.max_salary:,.0f} {self.interval}"
        return "Salary not specified"


class JobAggregate(BaseAggregateRoot):
    def __init__(
        self,
        id: UUID,
        title: str,
        company: str,
        location: JobLocation,
        description: str,
        source: str,
        external_url: str,
        date_posted: datetime,
        job_type: Optional[str] = None,
        salary: Optional[JobSalary] = None,
        benefits: Optional[List[str]] = None,
        requirements: Optional[List[str]] = None,
        is_remote: bool = False,
        created_at: Optional[datetime] = None,
    ):
        super().__init__(id, created_at)
        self.title = title
        self.company = company
        self.location = location
        self.description = description
        self.source = source  # e.g., "indeed", "linkedin", etc.
        self.external_url = external_url
        self.date_posted = date_posted
        self.job_type = job_type  # full-time, part-time, contract, etc.
        self.salary = salary
        self.benefits = benefits or []
        self.requirements = requirements or []
        self.is_remote = is_remote

    @classmethod
    def create_from_external(
        cls,
        title: str,
        company: str,
        location: JobLocation,
        description: str,
        source: str,
        external_url: str,
        date_posted: datetime,
        job_type: Optional[str] = None,
        salary: Optional[JobSalary] = None,
        benefits: Optional[List[str]] = None,
        requirements: Optional[List[str]] = None,
        is_remote: bool = False,
    ) -> "JobAggregate":
        return cls(
            id=uuid4(),
            title=title,
            company=company,
            location=location,
            description=description,
            source=source,
            external_url=external_url,
            date_posted=date_posted,
            job_type=job_type,
            salary=salary,
            benefits=benefits,
            requirements=requirements,
            is_remote=is_remote,
        )

    def is_software_engineering_role(self) -> bool:
        """Check if this job is likely a software engineering role"""
        tech_keywords = [
            "software engineer", "developer", "programmer", "data engineer", 
            "data scientist", "machine learning", "ai engineer", "backend", 
            "frontend", "full stack", "devops", "sre", "qa engineer", 
            "test engineer", "mobile developer", "web developer"
        ]
        
        title_lower = self.title.lower()
        description_lower = self.description.lower()
        
        return any(keyword in title_lower or keyword in description_lower 
                  for keyword in tech_keywords)

    def calculate_relevance_score(self, keywords: List[str]) -> float:
        """Calculate relevance score based on keyword matching"""
        if not keywords:
            return 0.0
            
        title_lower = self.title.lower()
        description_lower = self.description.lower()
        
        matches = 0
        for keyword in keywords:
            keyword_lower = keyword.lower()
            if keyword_lower in title_lower:
                matches += 2  # Title matches are worth more
            elif keyword_lower in description_lower:
                matches += 1
                
        return min(matches / len(keywords), 1.0)  # Normalize to 0-1