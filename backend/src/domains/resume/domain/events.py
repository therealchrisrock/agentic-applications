"""
Resume Domain Events
"""
from datetime import datetime
from dataclasses import dataclass, field

@dataclass(frozen=True)
class ResumeGeneratedEvent:
    """Event fired when a new resume is generated"""
    aggregate_id: str
    user_id: str
    template_id: str
    title: str
    occurred_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def event_type(self) -> str:
        return "ResumeGenerated"


@dataclass(frozen=True)
class ResumeUpdatedEvent:
    """Event fired when a resume is updated"""
    aggregate_id: str
    old_title: str
    new_title: str
    updated_at: datetime
    occurred_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def event_type(self) -> str:
        return "ResumeUpdated"


@dataclass(frozen=True)
class ResumeExportedEvent:
    """Event fired when a resume is exported"""
    aggregate_id: str
    format: str
    exported_at: datetime
    occurred_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def event_type(self) -> str:
        return "ResumeExported"


@dataclass(frozen=True)
class ResumeDeletedEvent:
    """Event fired when a resume is deleted"""
    aggregate_id: str
    user_id: str
    title: str
    deleted_at: datetime
    occurred_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def event_type(self) -> str:
        return "ResumeDeleted"


@dataclass(frozen=True)
class ResumeViewedEvent:
    """Event fired when a resume is viewed"""
    aggregate_id: str
    user_id: str
    view_count: int
    occurred_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def event_type(self) -> str:
        return "ResumeViewed"


@dataclass(frozen=True)
class ResumeSharedEvent:
    """Event fired when a resume is shared"""
    aggregate_id: str
    user_id: str
    share_method: str  # email, link, social
    shared_with: str  # email address or platform
    occurred_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def event_type(self) -> str:
        return "ResumeShared"