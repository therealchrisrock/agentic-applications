"""
Unit tests for Resume query handlers
"""
import pytest
from datetime import datetime
from unittest.mock import AsyncMock

from backend.src.domains.resume.application.handlers.resume_query_handler import ResumeQueryHandler
from backend.src.domains.resume.application.queries.resume_queries import (
    GetResumeByIdQuery,
    GetUserResumesQuery,
    GetResumesByStatusQuery,
    GetFavoriteResumesQuery,
    SearchResumesQuery,
    GetRecentResumesQuery,
    GetResumesByTemplateQuery,
    GetResumeStatsQuery,
    GetMostViewedResumesQuery,
    GetResumeExportHistoryQuery,
    GetResumePreviewsQuery
)
from backend.src.domains.resume.domain.resume_aggregate import Resume, ResumeStatus, ResumeContent, ResumeMetadata, ExportRecord, ExportFormat


class TestResumeQueryHandler:
    """Test ResumeQueryHandler"""

    @pytest.fixture
    def mock_resume_repository(self):
        return AsyncMock()

    @pytest.fixture
    def query_handler(self, mock_resume_repository):
        return ResumeQueryHandler(mock_resume_repository)

    @pytest.fixture
    def sample_resume(self):
        content = ResumeContent(
            structured_data={"name": "John Doe"},
            rendered_blocks=[{"type": "text", "content": "John Doe"}],
            generated_html="<p>John Doe</p>",
            generated_css="p { color: blue; }"
        )
        
        metadata = ResumeMetadata(
            job_title="Software Engineer",
            company="Tech Corp",
            target_industry="Technology"
        )
        
        return Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="Software Engineer Resume",
            content=content,
            metadata=metadata,
            status=ResumeStatus.COMPLETED,
            is_favorite=True,
            view_count=10,
            created_at=datetime(2023, 1, 1, 12, 0, 0),
            updated_at=datetime(2023, 1, 2, 12, 0, 0)
        )

    @pytest.fixture
    def sample_resume_list(self, sample_resume):
        resumes = []
        
        # First resume (the fixture)
        resumes.append(sample_resume)
        
        # Second resume
        content2 = ResumeContent(
            structured_data={"name": "Jane Smith"},
            rendered_blocks=[{"type": "text", "content": "Jane Smith"}]
        )
        
        metadata2 = ResumeMetadata(
            job_title="Product Manager",
            company="Startup Inc"
        )
        
        resume2 = Resume(
            id="resume-456",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-102",
            title="Product Manager Resume",
            content=content2,
            metadata=metadata2,
            status=ResumeStatus.DRAFT,
            is_favorite=False,
            view_count=5
        )
        resumes.append(resume2)
        
        return resumes


class TestGetResumeByIdQuery:
    """Test GetResumeByIdQuery handling"""

    async def test_handle_get_resume_by_id_success(
        self,
        query_handler,
        mock_resume_repository,
        sample_resume
    ):
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        query = GetResumeByIdQuery(
            resume_id="resume-123",
            user_id="user-456"
        )
        
        result = await query_handler.handle_get_resume_by_id(query)
        
        assert result is not None
        assert result.id == "resume-123"
        assert result.title == "Software Engineer Resume"
        assert result.user_id == "user-456"
        
        # Check that view count was incremented
        mock_resume_repository.save.assert_called_once()
        mock_resume_repository.get_by_id.assert_called_once_with("resume-123")

    async def test_handle_get_resume_by_id_not_found(
        self,
        query_handler,
        mock_resume_repository
    ):
        mock_resume_repository.get_by_id.return_value = None
        
        query = GetResumeByIdQuery(
            resume_id="nonexistent",
            user_id="user-456"
        )
        
        result = await query_handler.handle_get_resume_by_id(query)
        assert result is None

    async def test_handle_get_resume_by_id_wrong_user(
        self,
        query_handler,
        mock_resume_repository,
        sample_resume
    ):
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        query = GetResumeByIdQuery(
            resume_id="resume-123",
            user_id="wrong-user"  # Different from sample_resume.user_id
        )
        
        result = await query_handler.handle_get_resume_by_id(query)
        assert result is None


class TestGetUserResumesQuery:
    """Test GetUserResumesQuery handling"""

    async def test_handle_get_user_resumes(
        self,
        query_handler,
        mock_resume_repository,
        sample_resume_list
    ):
        mock_resume_repository.get_by_user_id.return_value = sample_resume_list
        
        query = GetUserResumesQuery(
            user_id="user-456",
            limit=20,
            offset=0
        )
        
        result = await query_handler.handle_get_user_resumes(query)
        
        assert len(result) == 2
        assert result[0].id == "resume-123"
        assert result[1].id == "resume-456"
        
        mock_resume_repository.get_by_user_id.assert_called_once_with("user-456", 20, 0)

    async def test_handle_get_user_resumes_empty(
        self,
        query_handler,
        mock_resume_repository
    ):
        mock_resume_repository.get_by_user_id.return_value = []
        
        query = GetUserResumesQuery(user_id="user-456")
        
        result = await query_handler.handle_get_user_resumes(query)
        
        assert result == []


class TestGetResumesByStatusQuery:
    """Test GetResumesByStatusQuery handling"""

    async def test_handle_get_resumes_by_status(
        self,
        query_handler,
        mock_resume_repository,
        sample_resume_list
    ):
        # Filter to only completed resumes
        completed_resumes = [r for r in sample_resume_list if r.status == ResumeStatus.COMPLETED]
        mock_resume_repository.get_by_user_and_status.return_value = completed_resumes
        
        query = GetResumesByStatusQuery(
            user_id="user-456",
            status="completed",
            limit=10,
            offset=0
        )
        
        result = await query_handler.handle_get_resumes_by_status(query)
        
        assert len(result) == 1
        assert result[0].status == "completed"
        
        mock_resume_repository.get_by_user_and_status.assert_called_once_with(
            "user-456", ResumeStatus.COMPLETED, 10, 0
        )

    async def test_handle_get_resumes_by_status_invalid_status(
        self,
        query_handler,
        mock_resume_repository
    ):
        query = GetResumesByStatusQuery(
            user_id="user-456",
            status="invalid_status"
        )
        
        result = await query_handler.handle_get_resumes_by_status(query)
        assert result == []


class TestGetFavoriteResumesQuery:
    """Test GetFavoriteResumesQuery handling"""

    async def test_handle_get_favorite_resumes(
        self,
        query_handler,
        mock_resume_repository,
        sample_resume_list
    ):
        # Filter to only favorite resumes
        favorite_resumes = [r for r in sample_resume_list if r.is_favorite]
        mock_resume_repository.get_favorites_by_user.return_value = favorite_resumes
        
        query = GetFavoriteResumesQuery(user_id="user-456")
        
        result = await query_handler.handle_get_favorite_resumes(query)
        
        assert len(result) == 1
        assert result[0].is_favorite is True
        
        mock_resume_repository.get_favorites_by_user.assert_called_once_with("user-456")


class TestSearchResumesQuery:
    """Test SearchResumesQuery handling"""

    async def test_handle_search_resumes(
        self,
        query_handler,
        mock_resume_repository,
        sample_resume_list
    ):
        mock_resume_repository.search_resumes.return_value = sample_resume_list
        
        query = SearchResumesQuery(
            user_id="user-456",
            query="Software Engineer",
            status="completed",
            template_id="template-101",
            is_favorite=True,
            limit=25,
            offset=5
        )
        
        result = await query_handler.handle_search_resumes(query)
        
        assert len(result) == 2
        
        mock_resume_repository.search_resumes.assert_called_once_with(
            user_id="user-456",
            query="Software Engineer",
            status=ResumeStatus.COMPLETED,
            template_id="template-101",
            is_favorite=True,
            created_after=None,
            created_before=None,
            limit=25,
            offset=5
        )

    async def test_handle_search_resumes_with_dates(
        self,
        query_handler,
        mock_resume_repository,
        sample_resume_list
    ):
        created_after = datetime(2023, 1, 1)
        created_before = datetime(2023, 12, 31)
        
        mock_resume_repository.search_resumes.return_value = sample_resume_list
        
        query = SearchResumesQuery(
            user_id="user-456",
            created_after=created_after,
            created_before=created_before
        )
        
        result = await query_handler.handle_search_resumes(query)
        
        mock_resume_repository.search_resumes.assert_called_once()
        args, kwargs = mock_resume_repository.search_resumes.call_args
        assert kwargs["created_after"] == created_after
        assert kwargs["created_before"] == created_before


class TestGetRecentResumesQuery:
    """Test GetRecentResumesQuery handling"""

    async def test_handle_get_recent_resumes(
        self,
        query_handler,
        mock_resume_repository,
        sample_resume_list
    ):
        mock_resume_repository.get_recent_resumes.return_value = sample_resume_list
        
        query = GetRecentResumesQuery(
            user_id="user-456",
            limit=5
        )
        
        result = await query_handler.handle_get_recent_resumes(query)
        
        assert len(result) == 2
        mock_resume_repository.get_recent_resumes.assert_called_once_with("user-456", 5)


class TestGetResumesByTemplateQuery:
    """Test GetResumesByTemplateQuery handling"""

    async def test_handle_get_resumes_by_template(
        self,
        query_handler,
        mock_resume_repository,
        sample_resume_list
    ):
        mock_resume_repository.get_by_template_id.return_value = sample_resume_list
        
        query = GetResumesByTemplateQuery(
            template_id="template-101",
            limit=100
        )
        
        result = await query_handler.handle_get_resumes_by_template(query)
        
        assert len(result) == 2
        mock_resume_repository.get_by_template_id.assert_called_once_with("template-101", 100)


class TestGetResumeStatsQuery:
    """Test GetResumeStatsQuery handling"""

    async def test_handle_get_resume_stats(
        self,
        query_handler,
        mock_resume_repository,
        sample_resume_list
    ):
        # Setup mock returns
        mock_resume_repository.count_by_user.return_value = 10
        mock_resume_repository.count_by_user_and_status.side_effect = [3, 5, 2]  # draft, completed, archived
        mock_resume_repository.get_favorites_by_user.return_value = [sample_resume_list[0]]
        mock_resume_repository.get_recent_resumes.return_value = [sample_resume_list[0]]
        mock_resume_repository.get_by_user_id.return_value = sample_resume_list
        
        query = GetResumeStatsQuery(user_id="user-456")
        
        result = await query_handler.handle_get_resume_stats(query)
        
        assert result.user_id == "user-456"
        assert result.total_resumes == 10
        assert result.draft_count == 3
        assert result.completed_count == 5
        assert result.archived_count == 2
        assert result.favorites_count == 1
        assert result.total_views == 15  # 10 + 5 from sample_resume_list
        assert result.most_recent_update == sample_resume_list[0].updated_at

    async def test_handle_get_resume_stats_no_recent(
        self,
        query_handler,
        mock_resume_repository
    ):
        mock_resume_repository.count_by_user.return_value = 0
        mock_resume_repository.count_by_user_and_status.return_value = 0
        mock_resume_repository.get_favorites_by_user.return_value = []
        mock_resume_repository.get_recent_resumes.return_value = []
        mock_resume_repository.get_by_user_id.return_value = []
        
        query = GetResumeStatsQuery(user_id="user-456")
        
        result = await query_handler.handle_get_resume_stats(query)
        
        assert result.total_resumes == 0
        assert result.total_views == 0
        assert result.most_recent_update is None


class TestGetMostViewedResumesQuery:
    """Test GetMostViewedResumesQuery handling"""

    async def test_handle_get_most_viewed_resumes(
        self,
        query_handler,
        mock_resume_repository,
        sample_resume_list
    ):
        # Sort by view count descending for most viewed
        sorted_resumes = sorted(sample_resume_list, key=lambda r: r.view_count, reverse=True)
        mock_resume_repository.get_most_viewed.return_value = sorted_resumes
        
        query = GetMostViewedResumesQuery(
            user_id="user-456",
            limit=5
        )
        
        result = await query_handler.handle_get_most_viewed_resumes(query)
        
        assert len(result) == 2
        assert result[0].view_count >= result[1].view_count
        mock_resume_repository.get_most_viewed.assert_called_once_with("user-456", 5)


class TestGetResumeExportHistoryQuery:
    """Test GetResumeExportHistoryQuery handling"""

    async def test_handle_get_resume_export_history(
        self,
        query_handler,
        mock_resume_repository,
        sample_resume
    ):
        # Add export records to the resume
        export_record = ExportRecord(
            format=ExportFormat.PDF,
            exported_at=datetime.utcnow(),
            file_path="/tmp/resume.pdf",
            download_url="https://example.com/download"
        )
        sample_resume._export_history = [export_record]
        
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        query = GetResumeExportHistoryQuery(
            resume_id="resume-123",
            user_id="user-456"
        )
        
        result = await query_handler.handle_get_resume_export_history(query)
        
        assert len(result) == 1
        assert result[0].format == "pdf"
        assert result[0].file_path == "/tmp/resume.pdf"
        
        mock_resume_repository.get_by_id.assert_called_once_with("resume-123")

    async def test_handle_get_resume_export_history_not_found(
        self,
        query_handler,
        mock_resume_repository
    ):
        mock_resume_repository.get_by_id.return_value = None
        
        query = GetResumeExportHistoryQuery(
            resume_id="nonexistent",
            user_id="user-456"
        )
        
        result = await query_handler.handle_get_resume_export_history(query)
        assert result == []

    async def test_handle_get_resume_export_history_wrong_user(
        self,
        query_handler,
        mock_resume_repository,
        sample_resume
    ):
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        query = GetResumeExportHistoryQuery(
            resume_id="resume-123",
            user_id="wrong-user"
        )
        
        result = await query_handler.handle_get_resume_export_history(query)
        assert result == []


class TestGetResumePreviewsQuery:
    """Test GetResumePreviewsQuery handling"""

    async def test_handle_get_resume_previews(
        self,
        query_handler,
        mock_resume_repository,
        sample_resume_list
    ):
        mock_resume_repository.get_by_user_id.return_value = sample_resume_list
        
        query = GetResumePreviewsQuery(
            user_id="user-456",
            limit=20,
            offset=0
        )
        
        result = await query_handler.handle_get_resume_previews(query)
        
        assert len(result) == 2
        assert result[0].id == "resume-123"
        assert result[0].job_title == "Software Engineer"
        assert result[0].company == "Tech Corp"
        assert result[1].id == "resume-456"
        assert result[1].job_title == "Product Manager"
        assert result[1].company == "Startup Inc"
        
        mock_resume_repository.get_by_user_id.assert_called_once_with("user-456", 20, 0)

    async def test_handle_get_resume_previews_with_status(
        self,
        query_handler,
        mock_resume_repository,
        sample_resume_list
    ):
        completed_resumes = [r for r in sample_resume_list if r.status == ResumeStatus.COMPLETED]
        mock_resume_repository.get_by_user_and_status.return_value = completed_resumes
        
        query = GetResumePreviewsQuery(
            user_id="user-456",
            status="completed",
            limit=10,
            offset=0
        )
        
        result = await query_handler.handle_get_resume_previews(query)
        
        assert len(result) == 1
        assert result[0].status == "completed"
        
        mock_resume_repository.get_by_user_and_status.assert_called_once_with(
            "user-456", ResumeStatus.COMPLETED, 10, 0
        )

    async def test_handle_get_resume_previews_invalid_status(
        self,
        query_handler,
        mock_resume_repository
    ):
        query = GetResumePreviewsQuery(
            user_id="user-456",
            status="invalid_status"
        )
        
        result = await query_handler.handle_get_resume_previews(query)
        assert result == []


class TestDTOConversion:
    """Test DTO conversion methods"""

    def test_resume_to_dto_conversion(self, query_handler, sample_resume):
        result = query_handler._resume_to_dto(sample_resume)
        
        assert result.id == "resume-123"
        assert result.user_id == "user-456"
        assert result.title == "Software Engineer Resume"
        assert result.status == "completed"
        assert result.is_favorite is True
        assert result.view_count == 10
        
        # Check content DTO
        assert result.content.structured_data == {"name": "John Doe"}
        assert len(result.content.rendered_blocks) == 1
        assert result.content.generated_html == "<p>John Doe</p>"
        assert result.content.generated_css == "p { color: blue; }"
        
        # Check metadata DTO
        assert result.metadata.job_title == "Software Engineer"
        assert result.metadata.company == "Tech Corp"
        assert result.metadata.target_industry == "Technology"

    def test_resume_to_preview_dto_conversion(self, query_handler, sample_resume):
        result = query_handler._resume_to_preview_dto(sample_resume)
        
        assert result.id == "resume-123"
        assert result.user_id == "user-456"
        assert result.template_id == "template-101"
        assert result.title == "Software Engineer Resume"
        assert result.status == "completed"
        assert result.is_favorite is True
        assert result.view_count == 10
        assert result.job_title == "Software Engineer"
        assert result.company == "Tech Corp"
        assert result.created_at == datetime(2023, 1, 1, 12, 0, 0)
        assert result.updated_at == datetime(2023, 1, 2, 12, 0, 0)