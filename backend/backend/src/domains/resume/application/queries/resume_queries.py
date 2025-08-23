"""
Resume Query Objects
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from dataclasses import dataclass


@dataclass(frozen=True)
class GetResumeByIdQuery:
    """Query to get resume by ID"""
    resume_id: str
    user_id: str  # For authorization


@dataclass(frozen=True)
class GetUserResumesQuery:
    """Query to get resumes by user ID"""
    user_id: str
    limit: int = 50
    offset: int = 0


@dataclass(frozen=True)
class GetResumesByStatusQuery:
    """Query to get resumes by status"""
    user_id: str
    status: str  # draft, completed, archived
    limit: int = 50
    offset: int = 0


@dataclass(frozen=True)
class GetFavoriteResumesQuery:
    """Query to get favorite resumes"""
    user_id: str


@dataclass(frozen=True)
class SearchResumesQuery:
    """Query to search resumes with filters"""
    user_id: str
    query: Optional[str] = None
    status: Optional[str] = None
    template_id: Optional[str] = None
    is_favorite: Optional[bool] = None
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    limit: int = 50
    offset: int = 0


@dataclass(frozen=True)
class GetRecentResumesQuery:
    """Query to get recent resumes"""
    user_id: str
    limit: int = 10


@dataclass(frozen=True)
class GetResumesByTemplateQuery:
    """Query to get resumes by template ID"""
    template_id: str
    limit: int = 50


@dataclass(frozen=True)
class GetResumeStatsQuery:
    """Query to get resume statistics for a user"""
    user_id: str


@dataclass(frozen=True)
class GetMostViewedResumesQuery:
    """Query to get most viewed resumes"""
    user_id: str
    limit: int = 10


@dataclass(frozen=True)
class GetResumeExportHistoryQuery:
    """Query to get resume export history"""
    resume_id: str
    user_id: str  # For authorization


@dataclass(frozen=True)
class GetResumePreviewsQuery:
    """Query to get resume previews (lightweight)"""
    user_id: str
    status: Optional[str] = None
    limit: int = 50
    offset: int = 0