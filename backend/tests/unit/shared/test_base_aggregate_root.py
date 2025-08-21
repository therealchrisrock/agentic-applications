import pytest
from uuid import uuid4

from src.shared.domain.base_aggregate_root import BaseAggregateRoot
from src.shared.domain.domain_event import DomainEvent


class __TestDomainEvent(DomainEvent):
    """Test implementation of DomainEvent."""

    def __init__(self, aggregate_id, event_data="test"):
        super().__init__(aggregate_id)
        self.event_data = event_data

    def to_dict(self):
        return {
            "event_id": str(self.event_id),
            "aggregate_id": str(self.aggregate_id),
            "occurred_on": self.occurred_on.isoformat(),
            "event_data": self.event_data,
        }


class __TestAggregateRoot(BaseAggregateRoot):
    """Test implementation of BaseAggregateRoot."""

    def __init__(self, entity_id=None, name="test"):
        super().__init__(entity_id)
        self.name = name

    def do_something(self):
        """Test method that raises a domain event."""
        event = _TestDomainEvent(self.id, "something happened")
        self.add_domain_event(event)


class TestBaseAggregateRoot:
    """Test cases for BaseAggregateRoot."""

    def test_aggregate_creation(self):
        """Test aggregate root creation."""
        aggregate = _TestAggregateRoot()

        assert len(aggregate.domain_events) == 0
        assert aggregate.name == "test"

    def test_add_domain_event(self):
        """Test adding domain events."""
        aggregate = _TestAggregateRoot()
        event1 = _TestDomainEvent(aggregate.id, "event1")
        event2 = _TestDomainEvent(aggregate.id, "event2")

        aggregate.add_domain_event(event1)
        aggregate.add_domain_event(event2)

        assert len(aggregate.domain_events) == 2
        assert event1 in aggregate.domain_events
        assert event2 in aggregate.domain_events

    def test_remove_domain_event(self):
        """Test removing domain events."""
        aggregate = _TestAggregateRoot()
        event1 = _TestDomainEvent(aggregate.id, "event1")
        event2 = _TestDomainEvent(aggregate.id, "event2")

        aggregate.add_domain_event(event1)
        aggregate.add_domain_event(event2)
        aggregate.remove_domain_event(event1)

        assert len(aggregate.domain_events) == 1
        assert event1 not in aggregate.domain_events
        assert event2 in aggregate.domain_events

    def test_remove_nonexistent_event(self):
        """Test removing an event that doesn't exist."""
        aggregate = _TestAggregateRoot()
        event = _TestDomainEvent(aggregate.id, "event")

        # Should not raise an exception
        aggregate.remove_domain_event(event)
        assert len(aggregate.domain_events) == 0

    def test_clear_domain_events(self):
        """Test clearing all domain events."""
        aggregate = _TestAggregateRoot()
        event1 = _TestDomainEvent(aggregate.id, "event1")
        event2 = _TestDomainEvent(aggregate.id, "event2")

        aggregate.add_domain_event(event1)
        aggregate.add_domain_event(event2)
        aggregate.clear_domain_events()

        assert len(aggregate.domain_events) == 0

    def test_domain_events_property_returns_copy(self):
        """Test that domain_events property returns a copy."""
        aggregate = _TestAggregateRoot()
        event = _TestDomainEvent(aggregate.id, "event")

        aggregate.add_domain_event(event)
        events_copy = aggregate.domain_events

        # Modifying the copy should not affect the original
        events_copy.clear()
        assert len(aggregate.domain_events) == 1

    def test_mark_events_as_committed(self):
        """Test marking events as committed clears them."""
        aggregate = _TestAggregateRoot()
        event1 = _TestDomainEvent(aggregate.id, "event1")
        event2 = _TestDomainEvent(aggregate.id, "event2")

        aggregate.add_domain_event(event1)
        aggregate.add_domain_event(event2)
        aggregate.mark_events_as_committed()

        assert len(aggregate.domain_events) == 0

    def test_business_operation_raises_event(self):
        """Test that business operations can raise domain events."""
        aggregate = _TestAggregateRoot()

        aggregate.do_something()

        assert len(aggregate.domain_events) == 1
        event = aggregate.domain_events[0]
        assert isinstance(event, _TestDomainEvent)
        assert event.aggregate_id == aggregate.id
        assert event.event_data == "something happened"
