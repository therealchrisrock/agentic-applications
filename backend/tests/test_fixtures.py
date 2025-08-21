"""
Test fixtures and utilities for the agentic resume backend tests.
"""

import pytest
import asyncio
from typing import AsyncGenerator, Generator
from uuid import uuid4, UUID
from unittest.mock import MagicMock, AsyncMock
from httpx import AsyncClient
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from src.api.main import app
from src.config.database import Base, get_async_session
from src.shared.domain.base_entity import BaseEntity
from src.shared.domain.base_aggregate_root import BaseAggregateRoot
from src.shared.domain.domain_event import DomainEvent

# Test Database Configuration
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    future=True,
)

TestAsyncSessionLocal = sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def async_session() -> AsyncGenerator[AsyncSession, None]:
    """Create a test database session."""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestAsyncSessionLocal() as session:
        yield session

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def async_client(
    async_session: AsyncSession,
) -> AsyncGenerator[AsyncClient, None]:
    """Create a test client with dependency overrides."""

    def get_test_session():
        return async_session

    app.dependency_overrides[get_async_session] = get_test_session

    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def sync_client() -> Generator[TestClient, None, None]:
    """Create a synchronous test client."""
    with TestClient(app) as client:
        yield client


@pytest.fixture
def mock_user_id() -> UUID:
    """Generate a mock user ID for testing."""
    return uuid4()


@pytest.fixture
def sample_user_id() -> UUID:
    """Return a consistent sample user ID for testing."""
    return UUID("123e4567-e89b-12d3-a456-426614174000")


@pytest.fixture
def auth_headers(sample_user_id: UUID) -> dict[str, str]:
    """Create authentication headers for testing."""
    return {"Authorization": "Bearer fake-jwt-token"}


# Domain Test Fixtures


class MockEntity(BaseEntity):
    """Test implementation of BaseEntity for testing purposes."""

    def __init__(self, entity_id=None, name="test", value=42):
        super().__init__(entity_id)
        self.name = name
        self.value = value


class MockEvent(DomainEvent):
    """Test implementation of DomainEvent for testing purposes."""

    def __init__(
        self, aggregate_id: UUID, message: str = "test event", data: dict = None
    ):
        super().__init__(aggregate_id)
        self.message = message
        self.data = data or {}

    def to_dict(self):
        return {
            "event_id": str(self.event_id),
            "aggregate_id": str(self.aggregate_id),
            "occurred_on": self.occurred_on.isoformat(),
            "message": self.message,
            "data": self.data,
            "event_type": "TestEvent",
        }


class MockAggregateRoot(BaseAggregateRoot):
    """Test implementation of BaseAggregateRoot for testing purposes."""

    def __init__(self, entity_id=None, name="test aggregate"):
        super().__init__(entity_id)
        self.name = name
        self._state = "initial"

    def change_state(self, new_state: str):
        """Business method that triggers a domain event."""
        old_state = self._state
        self._state = new_state

        event = MockEvent(
            self.id,
            f"State changed from {old_state} to {new_state}",
            {"old_state": old_state, "new_state": new_state},
        )
        self.add_domain_event(event)

    @property
    def state(self) -> str:
        return self._state


@pytest.fixture
def test_entity() -> MockEntity:
    """Create a test entity for testing."""
    return MockEntity(name="test entity", value=100)


@pytest.fixture
def test_aggregate() -> MockAggregateRoot:
    """Create a test aggregate root for testing."""
    return MockAggregateRoot(name="test aggregate")


@pytest.fixture
def test_event(test_aggregate: MockAggregateRoot) -> MockEvent:
    """Create a test domain event for testing."""
    return MockEvent(test_aggregate.id, "test message", {"key": "value"})


# Mock Fixtures


@pytest.fixture
def mock_async_session() -> AsyncMock:
    """Create a mock async database session."""
    session = AsyncMock(spec=AsyncSession)
    session.commit = AsyncMock()
    session.rollback = AsyncMock()
    session.close = AsyncMock()
    session.add = MagicMock()
    session.delete = MagicMock()
    session.execute = AsyncMock()
    session.scalar = AsyncMock()
    return session


@pytest.fixture
def mock_repository() -> MagicMock:
    """Create a mock repository for testing."""
    repository = MagicMock()
    repository.add = AsyncMock()
    repository.get_by_id = AsyncMock()
    repository.update = AsyncMock()
    repository.delete = AsyncMock()
    repository.list_all = AsyncMock(return_value=[])
    return repository


@pytest.fixture
def mock_unit_of_work() -> AsyncMock:
    """Create a mock unit of work for testing."""
    uow = AsyncMock()
    uow.commit = AsyncMock()
    uow.rollback = AsyncMock()
    uow.__aenter__ = AsyncMock(return_value=uow)
    uow.__aexit__ = AsyncMock(return_value=None)
    return uow


@pytest.fixture
def mock_event_dispatcher() -> MagicMock:
    """Create a mock event dispatcher for testing."""
    dispatcher = MagicMock()
    dispatcher.dispatch = AsyncMock()
    dispatcher.subscribe = MagicMock()
    return dispatcher


# Data Fixtures


@pytest.fixture
def sample_resume_data() -> dict:
    """Sample resume data for testing."""
    return {
        "title": "Software Engineer Resume",
        "content": {
            "sections": [
                {
                    "type": "personal_info",
                    "data": {
                        "name": "John Doe",
                        "email": "john.doe@example.com",
                        "phone": "+1234567890",
                    },
                },
                {
                    "type": "experience",
                    "data": [
                        {
                            "title": "Senior Developer",
                            "company": "Tech Corp",
                            "duration": "2020-2024",
                            "description": "Led development of web applications",
                        }
                    ],
                },
            ]
        },
    }


@pytest.fixture
def sample_job_data() -> dict:
    """Sample job data for testing."""
    return {
        "title": "Senior Software Engineer",
        "company": "Amazing Tech Co",
        "description": (
            "We are looking for a senior software engineer with expertise in Python, FastAPI, and cloud technologies."
        ),
        "requirements": [
            "5+ years of Python experience",
            "Experience with FastAPI or similar frameworks",
            "Knowledge of cloud platforms (AWS/GCP/Azure)",
            "Strong problem-solving skills",
        ],
        "location": "Remote",
        "salary_range": {"min": 120000, "max": 180000},
    }


@pytest.fixture
def sample_template_data() -> dict:
    """Sample template data for testing."""
    return {
        "name": "Professional Template",
        "description": "Clean and professional resume template",
        "structure": {
            "sections": [
                "personal_info",
                "summary",
                "experience",
                "education",
                "skills",
            ],
            "layout": "single_column",
        },
        "styles": {
            "font_family": "Arial",
            "font_size": 12,
            "colors": {"primary": "#000000", "secondary": "#666666"},
        },
    }


@pytest.fixture
def sample_user_profile() -> dict:
    """Sample user profile data for testing."""
    return {
        "name": "Jane Smith",
        "email": "jane.smith@example.com",
        "title": "Full Stack Developer",
        "summary": "Experienced developer with expertise in modern web technologies",
        "skills": ["Python", "JavaScript", "React", "FastAPI", "PostgreSQL"],
        "experience": [
            {
                "title": "Full Stack Developer",
                "company": "StartupCo",
                "duration": "2022-2024",
                "description": (
                    "Built scalable web applications using React and FastAPI"
                ),
            }
        ],
        "education": [
            {
                "degree": "Bachelor of Computer Science",
                "institution": "University of Technology",
                "year": "2020",
            }
        ],
    }


# Utility Functions for Tests


class TestUtils:
    """Utility functions for testing."""

    @staticmethod
    def create_test_entities(count: int) -> list[MockEntity]:
        """Create multiple test entities."""
        return [MockEntity(name=f"entity_{i}", value=i) for i in range(count)]

    @staticmethod
    def create_test_aggregates(count: int) -> list[MockAggregateRoot]:
        """Create multiple test aggregates."""
        return [MockAggregateRoot(name=f"aggregate_{i}") for i in range(count)]

    @staticmethod
    async def assert_events_dispatched(
        aggregate: MockAggregateRoot, expected_count: int
    ):
        """Assert that the expected number of events were raised."""
        assert len(aggregate.domain_events) == expected_count

    @staticmethod
    def assert_valid_uuid(value: str):
        """Assert that a string is a valid UUID."""
        UUID(value)  # Will raise ValueError if invalid

    @staticmethod
    def assert_iso_datetime(value: str):
        """Assert that a string is a valid ISO datetime."""
        from datetime import datetime

        datetime.fromisoformat(value.replace("Z", "+00:00"))


@pytest.fixture
def test_utils() -> TestUtils:
    """Provide test utility functions."""
    return TestUtils()
