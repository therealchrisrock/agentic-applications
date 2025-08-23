"""
Template Domain Events
"""
from datetime import datetime
from dataclasses import dataclass, field


@dataclass(frozen=True)
class TemplateCreatedEvent:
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
class TemplateUpdatedEvent:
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
class TemplateUsedEvent:
    """Event fired when a template is used to generate a resume"""
    aggregate_id: str
    usage_count: int
    occurred_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def event_type(self) -> str:
        return "TemplateUsed"


@dataclass(frozen=True)
class TemplateDeactivatedEvent:
    """Event fired when a template is deactivated"""
    aggregate_id: str
    deactivated_at: datetime
    occurred_at: datetime = field(default_factory=datetime.utcnow)

    @property
    def event_type(self) -> str:
        return "TemplateDeactivated"