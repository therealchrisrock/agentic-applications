"""
Unit tests for Resume domain events
"""
import pytest
from datetime import datetime
from freezegun import freeze_time

from backend.src.domains.resume.domain.events import (
    ResumeGeneratedEvent,
    ResumeUpdatedEvent,
    ResumeExportedEvent,
    ResumeDeletedEvent,
    ResumeViewedEvent,
    ResumeSharedEvent
)


class TestResumeGeneratedEvent:
    """Test ResumeGeneratedEvent"""

    def test_create_resume_generated_event(self):
        event = ResumeGeneratedEvent(
            aggregate_id="resume-123",
            user_id="user-456",
            template_id="template-789",
            title="My Resume"
        )
        
        assert event.aggregate_id == "resume-123"
        assert event.user_id == "user-456"
        assert event.template_id == "template-789"
        assert event.title == "My Resume"
        assert event.event_type == "ResumeGenerated"
        assert isinstance(event.occurred_at, datetime)

    @freeze_time("2023-01-01 12:00:00")
    def test_resume_generated_event_default_timestamp(self):
        event = ResumeGeneratedEvent(
            aggregate_id="resume-123",
            user_id="user-456",
            template_id="template-789",
            title="My Resume"
        )
        
        assert event.occurred_at == datetime(2023, 1, 1, 12, 0, 0)

    def test_resume_generated_event_immutable(self):
        event = ResumeGeneratedEvent(
            aggregate_id="resume-123",
            user_id="user-456",
            template_id="template-789",
            title="My Resume"
        )
        
        with pytest.raises(AttributeError):
            event.aggregate_id = "different-id"

    def test_resume_generated_event_equality(self):
        occurred_at = datetime.utcnow()
        
        event1 = ResumeGeneratedEvent(
            aggregate_id="resume-123",
            user_id="user-456",
            template_id="template-789",
            title="My Resume",
            occurred_at=occurred_at
        )
        
        event2 = ResumeGeneratedEvent(
            aggregate_id="resume-123",
            user_id="user-456",
            template_id="template-789",
            title="My Resume",
            occurred_at=occurred_at
        )
        
        assert event1 == event2


class TestResumeUpdatedEvent:
    """Test ResumeUpdatedEvent"""

    def test_create_resume_updated_event(self):
        updated_at = datetime.utcnow()
        event = ResumeUpdatedEvent(
            aggregate_id="resume-123",
            old_title="Old Title",
            new_title="New Title",
            updated_at=updated_at
        )
        
        assert event.aggregate_id == "resume-123"
        assert event.old_title == "Old Title"
        assert event.new_title == "New Title"
        assert event.updated_at == updated_at
        assert event.event_type == "ResumeUpdated"

    def test_resume_updated_event_title_change(self):
        updated_at = datetime(2023, 1, 1, 12, 0, 0)
        event = ResumeUpdatedEvent(
            aggregate_id="resume-123",
            old_title="Software Engineer",
            new_title="Senior Software Engineer",
            updated_at=updated_at
        )
        
        assert event.old_title == "Software Engineer"
        assert event.new_title == "Senior Software Engineer"


class TestResumeExportedEvent:
    """Test ResumeExportedEvent"""

    def test_create_resume_exported_event(self):
        exported_at = datetime.utcnow()
        event = ResumeExportedEvent(
            aggregate_id="resume-123",
            format="pdf",
            exported_at=exported_at
        )
        
        assert event.aggregate_id == "resume-123"
        assert event.format == "pdf"
        assert event.exported_at == exported_at
        assert event.event_type == "ResumeExported"

    def test_resume_exported_event_different_formats(self):
        formats = ["pdf", "docx", "html", "json"]
        
        for format_type in formats:
            event = ResumeExportedEvent(
                aggregate_id="resume-123",
                format=format_type,
                exported_at=datetime.utcnow()
            )
            
            assert event.format == format_type
            assert event.event_type == "ResumeExported"


class TestResumeDeletedEvent:
    """Test ResumeDeletedEvent"""

    def test_create_resume_deleted_event(self):
        deleted_at = datetime.utcnow()
        event = ResumeDeletedEvent(
            aggregate_id="resume-123",
            user_id="user-456",
            title="My Resume",
            deleted_at=deleted_at
        )
        
        assert event.aggregate_id == "resume-123"
        assert event.user_id == "user-456"
        assert event.title == "My Resume"
        assert event.deleted_at == deleted_at
        assert event.event_type == "ResumeDeleted"

    def test_resume_deleted_event_tracks_user_and_title(self):
        event = ResumeDeletedEvent(
            aggregate_id="resume-123",
            user_id="user-789",
            title="Important Resume",
            deleted_at=datetime.utcnow()
        )
        
        assert event.user_id == "user-789"
        assert event.title == "Important Resume"


class TestResumeViewedEvent:
    """Test ResumeViewedEvent"""

    def test_create_resume_viewed_event(self):
        event = ResumeViewedEvent(
            aggregate_id="resume-123",
            user_id="user-456",
            view_count=5
        )
        
        assert event.aggregate_id == "resume-123"
        assert event.user_id == "user-456"
        assert event.view_count == 5
        assert event.event_type == "ResumeViewed"
        assert isinstance(event.occurred_at, datetime)

    def test_resume_viewed_event_incremental_views(self):
        events = []
        for count in range(1, 6):
            event = ResumeViewedEvent(
                aggregate_id="resume-123",
                user_id="user-456",
                view_count=count
            )
            events.append(event)
            assert event.view_count == count


class TestResumeSharedEvent:
    """Test ResumeSharedEvent"""

    def test_create_resume_shared_event_email(self):
        event = ResumeSharedEvent(
            aggregate_id="resume-123",
            user_id="user-456",
            share_method="email",
            shared_with="recruiter@company.com"
        )
        
        assert event.aggregate_id == "resume-123"
        assert event.user_id == "user-456"
        assert event.share_method == "email"
        assert event.shared_with == "recruiter@company.com"
        assert event.event_type == "ResumeShared"

    def test_create_resume_shared_event_social(self):
        event = ResumeSharedEvent(
            aggregate_id="resume-123",
            user_id="user-456",
            share_method="social",
            shared_with="linkedin"
        )
        
        assert event.share_method == "social"
        assert event.shared_with == "linkedin"

    def test_create_resume_shared_event_link(self):
        event = ResumeSharedEvent(
            aggregate_id="resume-123",
            user_id="user-456",
            share_method="link",
            shared_with="public"
        )
        
        assert event.share_method == "link"
        assert event.shared_with == "public"

    def test_resume_shared_event_different_methods(self):
        methods = [
            ("email", "test@example.com"),
            ("link", "public"),
            ("social", "twitter"),
            ("social", "linkedin")
        ]
        
        for method, target in methods:
            event = ResumeSharedEvent(
                aggregate_id="resume-123",
                user_id="user-456",
                share_method=method,
                shared_with=target
            )
            
            assert event.share_method == method
            assert event.shared_with == target
            assert event.event_type == "ResumeShared"


class TestEventInheritance:
    """Test that all events properly inherit from BaseDomainEvent"""

    def test_all_events_have_event_type_property(self):
        events = [
            ResumeGeneratedEvent(
                aggregate_id="test", user_id="test", template_id="test", title="test"
            ),
            ResumeUpdatedEvent(
                aggregate_id="test", old_title="old", new_title="new", updated_at=datetime.utcnow()
            ),
            ResumeExportedEvent(
                aggregate_id="test", format="pdf", exported_at=datetime.utcnow()
            ),
            ResumeDeletedEvent(
                aggregate_id="test", user_id="test", title="test", deleted_at=datetime.utcnow()
            ),
            ResumeViewedEvent(
                aggregate_id="test", user_id="test", view_count=1
            ),
            ResumeSharedEvent(
                aggregate_id="test", user_id="test", share_method="email", shared_with="test@test.com"
            )
        ]
        
        for event in events:
            assert hasattr(event, 'event_type')
            assert isinstance(event.event_type, str)
            assert len(event.event_type) > 0

    def test_all_events_have_occurred_at(self):
        events = [
            ResumeGeneratedEvent(
                aggregate_id="test", user_id="test", template_id="test", title="test"
            ),
            ResumeUpdatedEvent(
                aggregate_id="test", old_title="old", new_title="new", updated_at=datetime.utcnow()
            ),
            ResumeExportedEvent(
                aggregate_id="test", format="pdf", exported_at=datetime.utcnow()
            ),
            ResumeDeletedEvent(
                aggregate_id="test", user_id="test", title="test", deleted_at=datetime.utcnow()
            ),
            ResumeViewedEvent(
                aggregate_id="test", user_id="test", view_count=1
            ),
            ResumeSharedEvent(
                aggregate_id="test", user_id="test", share_method="email", shared_with="test@test.com"
            )
        ]
        
        for event in events:
            assert hasattr(event, 'occurred_at')
            assert isinstance(event.occurred_at, datetime)

    def test_all_events_have_aggregate_id(self):
        events = [
            ResumeGeneratedEvent(
                aggregate_id="resume-123", user_id="test", template_id="test", title="test"
            ),
            ResumeUpdatedEvent(
                aggregate_id="resume-456", old_title="old", new_title="new", updated_at=datetime.utcnow()
            ),
            ResumeExportedEvent(
                aggregate_id="resume-789", format="pdf", exported_at=datetime.utcnow()
            ),
            ResumeDeletedEvent(
                aggregate_id="resume-101", user_id="test", title="test", deleted_at=datetime.utcnow()
            ),
            ResumeViewedEvent(
                aggregate_id="resume-202", user_id="test", view_count=1
            ),
            ResumeSharedEvent(
                aggregate_id="resume-303", user_id="test", share_method="email", shared_with="test@test.com"
            )
        ]
        
        expected_ids = ["resume-123", "resume-456", "resume-789", "resume-101", "resume-202", "resume-303"]
        
        for event, expected_id in zip(events, expected_ids):
            assert event.aggregate_id == expected_id


class TestEventTimestamps:
    """Test event timestamp behavior"""

    @freeze_time("2023-01-01 10:30:45")
    def test_events_use_current_time_when_not_provided(self):
        event = ResumeGeneratedEvent(
            aggregate_id="resume-123",
            user_id="user-456", 
            template_id="template-789",
            title="Test Resume"
        )
        
        assert event.occurred_at == datetime(2023, 1, 1, 10, 30, 45)

    def test_events_accept_custom_timestamp(self):
        custom_time = datetime(2022, 12, 25, 15, 30, 0)
        
        event = ResumeUpdatedEvent(
            aggregate_id="resume-123",
            old_title="old",
            new_title="new",
            updated_at=datetime.utcnow(),
            occurred_at=custom_time
        )
        
        assert event.occurred_at == custom_time

    def test_multiple_events_have_different_timestamps(self):
        import time
        
        event1 = ResumeViewedEvent(
            aggregate_id="resume-123",
            user_id="user-456",
            view_count=1
        )
        
        time.sleep(0.001)  # Small delay to ensure different timestamps
        
        event2 = ResumeViewedEvent(
            aggregate_id="resume-123",
            user_id="user-456",
            view_count=2
        )
        
        assert event1.occurred_at != event2.occurred_at
        assert event1.occurred_at < event2.occurred_at