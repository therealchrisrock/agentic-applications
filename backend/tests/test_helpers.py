"""
Test helper functions and utilities for the agentic resume backend tests.
"""

import asyncio
import json
from typing import Any, Dict, List, Optional, Type, TypeVar
from uuid import UUID, uuid4
from datetime import datetime
from unittest.mock import MagicMock, AsyncMock
from httpx import AsyncClient

from src.shared.domain.base_entity import BaseEntity
from src.shared.domain.base_aggregate_root import BaseAggregateRoot
from src.shared.domain.domain_event import DomainEvent

T = TypeVar("T")


class TestDataBuilder:
    """Builder class for creating test data."""

    @staticmethod
    def user_data(
        name: str = "Test User", email: str = "test@example.com", **kwargs
    ) -> Dict[str, Any]:
        """Build user test data."""
        data = {
            "name": name,
            "email": email,
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
        }
        data.update(kwargs)
        return data

    @staticmethod
    def resume_data(
        title: str = "Test Resume", user_id: Optional[UUID] = None, **kwargs
    ) -> Dict[str, Any]:
        """Build resume test data."""
        data = {
            "title": title,
            "user_id": str(user_id or uuid4()),
            "content": {
                "sections": [
                    {
                        "type": "personal_info",
                        "data": {"name": "John Doe", "email": "john@example.com"},
                    }
                ]
            },
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
        }
        data.update(kwargs)
        return data

    @staticmethod
    def job_data(
        title: str = "Software Engineer", company: str = "Test Company", **kwargs
    ) -> Dict[str, Any]:
        """Build job test data."""
        data = {
            "title": title,
            "company": company,
            "description": "Great opportunity for a software engineer",
            "requirements": ["Python", "FastAPI", "PostgreSQL"],
            "location": "Remote",
            "salary_range": {"min": 80000, "max": 120000},
            "status": "open",
            "created_at": datetime.utcnow().isoformat(),
        }
        data.update(kwargs)
        return data

    @staticmethod
    def template_data(name: str = "Professional Template", **kwargs) -> Dict[str, Any]:
        """Build template test data."""
        data = {
            "name": name,
            "description": "A professional resume template",
            "structure": {
                "sections": ["personal_info", "experience", "education", "skills"],
                "layout": "single_column",
            },
            "styles": {
                "font_family": "Arial",
                "font_size": 12,
                "colors": {"primary": "#000000", "secondary": "#666666"},
            },
            "created_at": datetime.utcnow().isoformat(),
        }
        data.update(kwargs)
        return data


class MockFactory:
    """Factory for creating mock objects."""

    @staticmethod
    def create_mock_repository(
        return_values: Optional[Dict[str, Any]] = None,
    ) -> MagicMock:
        """Create a mock repository with predefined return values."""
        repository = MagicMock()

        # Set default return values
        defaults = {
            "add": None,
            "get_by_id": None,
            "update": None,
            "delete": None,
            "list_all": [],
        }

        if return_values:
            defaults.update(return_values)

        # Configure async methods
        for method_name, return_value in defaults.items():
            if asyncio.iscoroutinefunction(getattr(repository, method_name, None)):
                setattr(repository, method_name, AsyncMock(return_value=return_value))
            else:
                repository.configure_mock(
                    **{f"{method_name}.return_value": return_value}
                )

        return repository

    @staticmethod
    def create_mock_command_handler(return_value: Any = None) -> AsyncMock:
        """Create a mock command handler."""
        handler = AsyncMock()
        handler.handle.return_value = return_value
        return handler

    @staticmethod
    def create_mock_query_handler(return_value: Any = None) -> AsyncMock:
        """Create a mock query handler."""
        handler = AsyncMock()
        handler.handle.return_value = return_value
        return handler

    @staticmethod
    def create_mock_event_handler() -> AsyncMock:
        """Create a mock event handler."""
        handler = AsyncMock()
        handler.handle.return_value = None
        return handler


class ApiTestHelper:
    """Helper class for API testing."""

    @staticmethod
    async def make_authenticated_request(
        client: AsyncClient, method: str, url: str, token: str = "fake-token", **kwargs
    ) -> Any:
        """Make an authenticated request to the API."""
        headers = kwargs.pop("headers", {})
        headers["Authorization"] = f"Bearer {token}"

        response = await client.request(method, url, headers=headers, **kwargs)
        return response

    @staticmethod
    async def assert_response_status(response: Any, expected_status: int):
        """Assert that response has expected status code."""
        assert response.status_code == expected_status, (
            f"Expected status {expected_status}, got {response.status_code}. "
            f"Response: {response.text}"
        )

    @staticmethod
    async def assert_response_json_contains(response: Any, expected_keys: List[str]):
        """Assert that response JSON contains expected keys."""
        data = response.json()
        for key in expected_keys:
            assert key in data, f"Key '{key}' not found in response: {data}"

    @staticmethod
    async def assert_validation_error(response: Any, field_name: str):
        """Assert that response contains a validation error for a specific field."""
        assert response.status_code == 422
        data = response.json()
        assert "detail" in data

        # Check if it's a FastAPI validation error format
        if isinstance(data["detail"], list):
            field_errors = [
                error
                for error in data["detail"]
                if error.get("loc", [])[-1] == field_name
            ]
            assert (
                len(field_errors) > 0
            ), f"No validation error found for field '{field_name}'"


class DomainTestHelper:
    """Helper class for domain testing."""

    @staticmethod
    def assert_entity_equality(entity1: BaseEntity, entity2: BaseEntity):
        """Assert that two entities are equal based on their ID."""
        assert entity1 == entity2
        assert entity1.id == entity2.id

    @staticmethod
    def assert_aggregate_has_events(aggregate: BaseAggregateRoot, event_count: int):
        """Assert that aggregate has the expected number of events."""
        assert len(aggregate.domain_events) == event_count

    @staticmethod
    def assert_aggregate_has_event_type(
        aggregate: BaseAggregateRoot, event_type: Type[DomainEvent]
    ):
        """Assert that aggregate has an event of the specified type."""
        events_of_type = [
            event for event in aggregate.domain_events if isinstance(event, event_type)
        ]
        assert len(events_of_type) > 0, f"No events of type {event_type.__name__} found"

    @staticmethod
    def get_events_of_type(
        aggregate: BaseAggregateRoot, event_type: Type[T]
    ) -> List[T]:
        """Get all events of a specific type from an aggregate."""
        return [
            event for event in aggregate.domain_events if isinstance(event, event_type)
        ]

    @staticmethod
    def assert_event_data(event: DomainEvent, expected_data: Dict[str, Any]):
        """Assert that event contains expected data."""
        event_dict = event.to_dict()
        for key, expected_value in expected_data.items():
            assert key in event_dict, f"Key '{key}' not found in event data"
            assert (
                event_dict[key] == expected_value
            ), f"Expected '{key}' to be {expected_value}, got {event_dict[key]}"


class DatabaseTestHelper:
    """Helper class for database testing."""

    @staticmethod
    async def clear_all_tables(session):
        """Clear all tables in the test database."""
        # This would need to be implemented based on your actual models
        # For now, it's a placeholder
        pass

    @staticmethod
    async def seed_test_data(session, data: Dict[str, List[Dict[str, Any]]]):
        """Seed the database with test data."""
        # This would need to be implemented based on your actual models
        # For now, it's a placeholder
        pass


class ValidationTestHelper:
    """Helper class for validation testing."""

    @staticmethod
    def assert_valid_uuid(value: str):
        """Assert that a string is a valid UUID."""
        try:
            UUID(value)
        except ValueError:
            raise AssertionError(f"'{value}' is not a valid UUID")

    @staticmethod
    def assert_valid_email(email: str):
        """Assert that a string is a valid email format."""
        import re

        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        assert re.match(email_pattern, email), f"'{email}' is not a valid email format"

    @staticmethod
    def assert_valid_iso_datetime(datetime_str: str):
        """Assert that a string is a valid ISO datetime."""
        try:
            datetime.fromisoformat(datetime_str.replace("Z", "+00:00"))
        except ValueError:
            raise AssertionError(f"'{datetime_str}' is not a valid ISO datetime")

    @staticmethod
    def assert_non_empty_string(value: str, field_name: str = "field"):
        """Assert that a string is not empty or just whitespace."""
        assert isinstance(value, str), f"{field_name} must be a string"
        assert value.strip(), f"{field_name} cannot be empty or just whitespace"


class JsonHelper:
    """Helper class for JSON operations in tests."""

    @staticmethod
    def assert_json_structure(data: Dict[str, Any], expected_structure: Dict[str, Any]):
        """Assert that JSON data matches expected structure."""
        for key, expected_type in expected_structure.items():
            assert key in data, f"Key '{key}' not found in data"

            if expected_type is not None:
                actual_value = data[key]
                if isinstance(expected_type, type):
                    assert isinstance(actual_value, expected_type), (
                        f"Expected '{key}' to be {expected_type.__name__}, "
                        f"got {type(actual_value).__name__}"
                    )
                elif isinstance(expected_type, dict):
                    assert isinstance(
                        actual_value, dict
                    ), f"Expected '{key}' to be a dict"
                    JsonHelper.assert_json_structure(actual_value, expected_type)
                elif isinstance(expected_type, list) and len(expected_type) > 0:
                    assert isinstance(
                        actual_value, list
                    ), f"Expected '{key}' to be a list"
                    if actual_value:  # Only check structure if list is not empty
                        JsonHelper.assert_json_structure(
                            actual_value[0], expected_structure[0]
                        )

    @staticmethod
    def load_json_fixture(filename: str) -> Dict[str, Any]:
        """Load JSON data from a fixture file."""
        import os

        fixture_path = os.path.join(os.path.dirname(__file__), "fixtures", filename)
        with open(fixture_path, "r") as f:
            return json.load(f)
