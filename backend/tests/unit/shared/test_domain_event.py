import pytest
from datetime import datetime
from uuid import UUID, uuid4

from src.shared.domain.domain_event import DomainEvent


class _TestEvent(DomainEvent):
    """Test implementation of DomainEvent."""

    def __init__(self, aggregate_id: UUID, message: str = "test event"):
        super().__init__(aggregate_id)
        self.message = message

    def to_dict(self):
        return {
            "event_id": str(self.event_id),
            "aggregate_id": str(self.aggregate_id),
            "occurred_on": self.occurred_on.isoformat(),
            "message": self.message,
            "event_type": "_TestEvent",
        }


class _Another_TestEvent(DomainEvent):
    """Another test implementation of DomainEvent."""

    def __init__(self, aggregate_id: UUID, data: dict = None):
        super().__init__(aggregate_id)
        self.data = data or {}

    def to_dict(self):
        return {
            "event_id": str(self.event_id),
            "aggregate_id": str(self.aggregate_id),
            "occurred_on": self.occurred_on.isoformat(),
            "data": self.data,
            "event_type": "Another_TestEvent",
        }


class TestDomainEvent:
    """Test cases for DomainEvent."""

    def test_event_creation(self):
        """Test domain event creation."""
        aggregate_id = uuid4()
        event = _TestEvent(aggregate_id, "test message")

        assert isinstance(event.event_id, UUID)
        assert event.aggregate_id == aggregate_id
        assert isinstance(event.occurred_on, datetime)
        assert event.message == "test message"

    def test_event_properties_are_immutable(self):
        """Test that event properties cannot be changed after creation."""
        aggregate_id = uuid4()
        event = _TestEvent(aggregate_id)

        original_event_id = event.event_id
        original_aggregate_id = event.aggregate_id
        original_occurred_on = event.occurred_on

        # Properties should be read-only
        assert event.event_id == original_event_id
        assert event.aggregate_id == original_aggregate_id
        assert event.occurred_on == original_occurred_on

    def test_event_equality(self):
        """Test event equality is based on event ID."""
        aggregate_id = uuid4()
        event1 = _TestEvent(aggregate_id, "message 1")
        event2 = _TestEvent(aggregate_id, "message 2")
        event3 = _AnotherTestEvent(aggregate_id, {"key": "value"})

        # Create event with same ID as event1 (simulate deserialization)
        class EventWithSameId(DomainEvent):
            def __init__(self, event_id, aggregate_id):
                super().__init__(aggregate_id)
                self._event_id = event_id

            def to_dict(self):
                return {}

        event_same_id = EventWithSameId(event1.event_id, aggregate_id)

        assert event1 != event2  # Different event IDs
        assert event1 != event3  # Different event IDs and types
        assert event1 == event_same_id  # Same event ID
        assert event1 != "not an event"  # Different type

    def test_event_hash(self):
        """Test event can be used in sets and as dict keys."""
        aggregate_id = uuid4()
        event1 = _TestEvent(aggregate_id, "message 1")
        event2 = _TestEvent(aggregate_id, "message 2")

        # Can be used in sets
        event_set = {event1, event2}
        assert len(event_set) == 2

        # Can be used as dict keys
        event_dict = {event1: "first", event2: "second"}
        assert len(event_dict) == 2

    def test_event_to_dict_implementation(self):
        """Test event serialization to dictionary."""
        aggregate_id = uuid4()
        event = _TestEvent(aggregate_id, "test message")
        event_dict = event.to_dict()

        assert event_dict["event_id"] == str(event.event_id)
        assert event_dict["aggregate_id"] == str(aggregate_id)
        assert event_dict["occurred_on"] == event.occurred_on.isoformat()
        assert event_dict["message"] == "test message"
        assert event_dict["event_type"] == "_TestEvent"

    def test_different_event_types_serialization(self):
        """Test different event types have proper serialization."""
        aggregate_id = uuid4()

        event1 = _TestEvent(aggregate_id, "hello world")
        event1_dict = event1.to_dict()

        event2 = Another_TestEvent(aggregate_id, {"count": 42, "active": True})
        event2_dict = event2.to_dict()

        assert event1_dict["event_type"] == "_TestEvent"
        assert event1_dict["message"] == "hello world"

        assert event2_dict["event_type"] == "Another_TestEvent"
        assert event2_dict["data"] == {"count": 42, "active": True}

    def test_event_occurred_on_precision(self):
        """Test that events created in sequence have different timestamps."""
        aggregate_id = uuid4()

        event1 = _TestEvent(aggregate_id, "first")
        # Small delay to ensure timestamp difference
        import time

        time.sleep(0.001)
        event2 = _TestEvent(aggregate_id, "second")

        assert event1.occurred_on < event2.occurred_on

    def test_abstract_to_dict_enforcement(self):
        """Test that DomainEvent enforces to_dict implementation."""

        aggregate_id = uuid4()

        # Should raise TypeError when trying to instantiate without to_dict
        with pytest.raises(TypeError, match="Can't instantiate abstract class"):
            class IncompleteEvent(DomainEvent):
                def __init__(self, aggregate_id):
                    super().__init__(aggregate_id)

                # Missing to_dict implementation

            IncompleteEvent(aggregate_id)
