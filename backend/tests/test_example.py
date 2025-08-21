"""
Example test file to verify test setup is working correctly.
This file can be deleted once the testing framework is verified.
"""

import pytest
from uuid import UUID

from tests.test_fixtures import MockEntity, MockAggregateRoot, MockEvent, sample_user_id
from tests.test_helpers import TestDataBuilder, ValidationTestHelper


class TestExampleBasic:
    """Basic tests to verify test framework is working."""

    def test_simple_assertion(self):
        """Test that basic assertions work."""
        assert 1 + 1 == 2
        assert "hello" == "hello"
        assert [1, 2, 3] == [1, 2, 3]

    def test_fixtures_work(self, sample_user_id):
        """Test that fixtures are working."""
        assert isinstance(sample_user_id, UUID)
        assert str(sample_user_id) == "123e4567-e89b-12d3-a456-426614174000"

    def test_test_entity_fixture(self, test_entity):
        """Test that test entity fixture works."""
        assert isinstance(test_entity, MockEntity)
        assert test_entity.name == "test entity"
        assert test_entity.value == 100

    def test_test_aggregate_fixture(self, test_aggregate):
        """Test that test aggregate fixture works."""
        assert isinstance(test_aggregate, MockAggregateRoot)
        assert test_aggregate.name == "test aggregate"
        assert test_aggregate.state == "initial"
        assert len(test_aggregate.domain_events) == 0


class TestExampleDomainHelpers:
    """Test domain test helpers."""

    def test_aggregate_state_change(self, test_aggregate):
        """Test aggregate state change triggers events."""
        test_aggregate.change_state("active")

        assert test_aggregate.state == "active"
        assert len(test_aggregate.domain_events) == 1

        event = test_aggregate.domain_events[0]
        assert isinstance(event, MockEvent)
        assert event.aggregate_id == test_aggregate.id


class TestExampleBuilders:
    """Test data builders."""

    def test_user_data_builder(self):
        """Test user data builder."""
        user_data = TestDataBuilder.user_data(name="John Doe", email="john@example.com")

        assert user_data["name"] == "John Doe"
        assert user_data["email"] == "john@example.com"
        assert "created_at" in user_data
        assert "updated_at" in user_data

    def test_resume_data_builder(self):
        """Test resume data builder."""
        resume_data = TestDataBuilder.resume_data(title="My Resume")

        assert resume_data["title"] == "My Resume"
        assert "user_id" in resume_data
        assert "content" in resume_data
        assert "sections" in resume_data["content"]


class TestExampleValidationHelpers:
    """Test validation helpers."""

    def test_uuid_validation(self, sample_user_id):
        """Test UUID validation helper."""
        ValidationTestHelper.assert_valid_uuid(str(sample_user_id))

        with pytest.raises(AssertionError):
            ValidationTestHelper.assert_valid_uuid("not-a-uuid")

    def test_email_validation(self):
        """Test email validation helper."""
        ValidationTestHelper.assert_valid_email("test@example.com")
        ValidationTestHelper.assert_valid_email("user.name+tag@domain.co.uk")

        with pytest.raises(AssertionError):
            ValidationTestHelper.assert_valid_email("invalid-email")

        with pytest.raises(AssertionError):
            ValidationTestHelper.assert_valid_email("@domain.com")


@pytest.mark.asyncio
class TestExampleAsync:
    """Test async functionality."""

    async def test_async_test_works(self):
        """Test that async tests work."""
        import asyncio

        async def async_function():
            await asyncio.sleep(0.001)
            return "hello"

        result = await async_function()
        assert result == "hello"

    async def test_mock_repository(self, mock_repository):
        """Test that mock repository works."""
        await mock_repository.add("test")
        mock_repository.add.assert_called_once_with("test")

        mock_repository.get_by_id.return_value = "found"
        result = await mock_repository.get_by_id("123")
        assert result == "found"


@pytest.mark.integration
class TestExampleIntegration:
    """Example integration tests."""

    async def test_async_client_fixture(self, async_client):
        """Test that async client fixture works."""
        response = await async_client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}


@pytest.mark.unit
class TestExampleUnit:
    """Example unit tests."""

    def test_unit_test_marker(self):
        """Test that unit test marker works."""
        assert True


# This test should pass to verify everything is working
def test_framework_ready():
    """Meta test to verify the test framework is ready."""
    assert True, "Test framework is working correctly!"
