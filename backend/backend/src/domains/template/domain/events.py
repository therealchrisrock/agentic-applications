"""
Template Domain Events
"""
from datetime import datetime
from dataclasses import dataclass, field

from backend.src.shared.domain.base_domain_event import BaseDomainEvent


@dataclass(frozen=True)
class TemplateCreatedEvent(BaseDomainEvent):
    """Event fired when a new template is created"""
    aggregate_id: str
    name: str
    category: str
    is_public: bool
    occurred_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def event_type(self) -> str:
        return "TemplateCreated"


@dataclass(frozen=True)
class TemplateUpdatedEvent(BaseDomainEvent):
    """Event fired when a template is updated"""
    aggregate_id: str
    old_name: str
    new_name: str
    updated_at: datetime
    occurred_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def event_type(self) -> str:
        return "TemplateUpdated"


@dataclass(frozen=True)
class TemplateUsedEvent(BaseDomainEvent):
    """Event fired when a template is used to generate a resume"""
    aggregate_id: str
    usage_count: int
    occurred_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def event_type(self) -> str:
        return "TemplateUsed"


@dataclass(frozen=True)
class TemplateDeactivatedEvent(BaseDomainEvent):
    """Event fired when a template is deactivated"""
    aggregate_id: str
    deactivated_at: datetime
    occurred_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def event_type(self) -> str:
        return "TemplateDeactivated"