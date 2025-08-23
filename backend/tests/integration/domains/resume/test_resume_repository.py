"""
Integration tests for Resume repository
"""
import pytest
from datetime import datetime, timedelta
from typing import List, Optional

from backend.src.domains.resume.domain.resume_repository import ResumeRepository
from backend.src.domains.resume.domain.resume_aggregate import Resume, ResumeStatus, ResumeContent, ResumeMetadata, ExportRecord, ExportFormat


class MockResumeRepository(ResumeRepository):
    """Mock implementation of ResumeRepository for testing"""

    def __init__(self):
        self._resumes: List[Resume] = []

    async def save(self, resume: Resume) -> None:
        # Remove existing resume with same ID
        self._resumes = [r for r in self._resumes if r.id != resume.id]
        # Add the new/updated resume
        self._resumes.append(resume)

    async def get_by_id(self, resume_id: str) -> Optional[Resume]:
        for resume in self._resumes:
            if resume.id == resume_id:
                return resume
        return None

    async def get_by_user_id(self, user_id: str, limit: int = 50, offset: int = 0) -> List[Resume]:
        user_resumes = [r for r in self._resumes if r.user_id == user_id]
        user_resumes.sort(key=lambda x: x.updated_at, reverse=True)
        return user_resumes[offset:offset + limit]

    async def get_by_user_and_status(
        self, 
        user_id: str, 
        status: ResumeStatus,
        limit: int = 50, 
        offset: int = 0
    ) -> List[Resume]:
        filtered_resumes = [
            r for r in self._resumes 
            if r.user_id == user_id and r.status == status
        ]
        filtered_resumes.sort(key=lambda x: x.updated_at, reverse=True)
        return filtered_resumes[offset:offset + limit]

    async def get_favorites_by_user(self, user_id: str) -> List[Resume]:
        favorites = [
            r for r in self._resumes 
            if r.user_id == user_id and r.is_favorite
        ]
        favorites.sort(key=lambda x: x.updated_at, reverse=True)
        return favorites

    async def search_resumes(
        self,
        user_id: str,
        query: Optional[str] = None,
        status: Optional[ResumeStatus] = None,
        template_id: Optional[str] = None,
        is_favorite: Optional[bool] = None,
        created_after: Optional[datetime] = None,
        created_before: Optional[datetime] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Resume]:
        results = [r for r in self._resumes if r.user_id == user_id]
        
        if query:
            results = [
                r for r in results 
                if query.lower() in r.title.lower() or 
                (r.metadata.job_title and query.lower() in r.metadata.job_title.lower()) or
                (r.metadata.company and query.lower() in r.metadata.company.lower())
            ]
        
        if status:
            results = [r for r in results if r.status == status]
        
        if template_id:
            results = [r for r in results if r.template_id == template_id]
        
        if is_favorite is not None:
            results = [r for r in results if r.is_favorite == is_favorite]
        
        if created_after:
            results = [r for r in results if r.created_at >= created_after]
        
        if created_before:
            results = [r for r in results if r.created_at <= created_before]
        
        results.sort(key=lambda x: x.updated_at, reverse=True)
        return results[offset:offset + limit]

    async def get_recent_resumes(self, user_id: str, limit: int = 10) -> List[Resume]:
        user_resumes = [r for r in self._resumes if r.user_id == user_id]
        user_resumes.sort(key=lambda x: x.updated_at, reverse=True)
        return user_resumes[:limit]

    async def get_by_template_id(self, template_id: str, limit: int = 50) -> List[Resume]:
        template_resumes = [r for r in self._resumes if r.template_id == template_id]
        template_resumes.sort(key=lambda x: x.created_at, reverse=True)
        return template_resumes[:limit]

    async def count_by_user(self, user_id: str) -> int:
        return len([r for r in self._resumes if r.user_id == user_id])

    async def count_by_user_and_status(self, user_id: str, status: ResumeStatus) -> int:
        return len([r for r in self._resumes if r.user_id == user_id and r.status == status])

    async def delete(self, resume_id: str) -> None:
        self._resumes = [r for r in self._resumes if r.id != resume_id]

    async def exists(self, resume_id: str) -> bool:
        return any(r.id == resume_id for r in self._resumes)

    async def get_most_viewed(self, user_id: str, limit: int = 10) -> List[Resume]:
        user_resumes = [r for r in self._resumes if r.user_id == user_id]
        user_resumes.sort(key=lambda x: x.view_count, reverse=True)
        return user_resumes[:limit]

    async def get_export_history(self, resume_id: str) -> List[dict]:
        resume = await self.get_by_id(resume_id)
        if resume:
            return [record.to_dict() for record in resume.export_history]
        return []

    def clear(self):
        """Helper method to clear all resumes for testing"""
        self._resumes.clear()


@pytest.fixture
def repository():
    repo = MockResumeRepository()
    yield repo
    repo.clear()


@pytest.fixture
def sample_content():
    return ResumeContent(
        structured_data={"name": "John Doe", "email": "john@example.com"},
        rendered_blocks=[
            {"type": "heading", "content": "John Doe"},
            {"type": "text", "content": "john@example.com"}
        ],
        generated_html="<h1>John Doe</h1><p>john@example.com</p>",
        generated_css="h1 { color: blue; }"
    )


@pytest.fixture
def sample_metadata():
    return ResumeMetadata(
        job_title="Software Engineer",
        company="Tech Corp",
        target_industry="Technology",
        experience_level="mid"
    )


@pytest.fixture
async def sample_resumes(repository, sample_content, sample_metadata):
    resumes = []
    
    # Resume 1 - Completed, Favorite
    resume1 = Resume(
        id="resume-1",
        user_id="user-123",
        profile_id="profile-456",
        template_id="template-789",
        title="Senior Software Engineer",
        content=sample_content,
        metadata=sample_metadata,
        status=ResumeStatus.COMPLETED,
        is_favorite=True,
        view_count=15,
        created_at=datetime(2023, 1, 1, 12, 0, 0),
        updated_at=datetime(2023, 1, 5, 12, 0, 0)
    )
    resumes.append(resume1)
    await repository.save(resume1)
    
    # Resume 2 - Draft, Not Favorite
    content2 = ResumeContent(
        structured_data={"name": "Jane Smith"},
        rendered_blocks=[{"type": "text", "content": "Jane Smith"}]
    )
    metadata2 = ResumeMetadata(
        job_title="Product Manager",
        company="Startup Inc",
        experience_level="senior"
    )
    
    resume2 = Resume(
        id="resume-2",
        user_id="user-123",
        profile_id="profile-456",
        template_id="template-101",
        title="Product Manager Resume",
        content=content2,
        metadata=metadata2,
        status=ResumeStatus.DRAFT,
        is_favorite=False,
        view_count=8,
        created_at=datetime(2023, 1, 2, 12, 0, 0),
        updated_at=datetime(2023, 1, 4, 12, 0, 0)
    )
    resumes.append(resume2)
    await repository.save(resume2)
    
    # Resume 3 - Archived, Different User
    resume3 = Resume(
        id="resume-3",
        user_id="user-456",
        profile_id="profile-789",
        template_id="template-789",
        title="Archived Resume",
        content=sample_content,
        status=ResumeStatus.ARCHIVED,
        view_count=3,
        created_at=datetime(2023, 1, 3, 12, 0, 0),
        updated_at=datetime(2023, 1, 3, 12, 0, 0)
    )
    resumes.append(resume3)
    await repository.save(resume3)
    
    return resumes


class TestMockResumeRepository:
    """Test the mock resume repository implementation"""


class TestResumeRepositoryBasicOperations:
    """Test basic CRUD operations"""

    async def test_save_and_get_by_id(self, repository, sample_content, sample_metadata):
        resume = Resume(
            id="test-resume",
            user_id="test-user",
            profile_id="test-profile",
            template_id="test-template",
            title="Test Resume",
            content=sample_content,
            metadata=sample_metadata
        )
        
        await repository.save(resume)
        
        retrieved = await repository.get_by_id("test-resume")
        assert retrieved is not None
        assert retrieved.id == "test-resume"
        assert retrieved.title == "Test Resume"

    async def test_get_by_id_not_found(self, repository):
        result = await repository.get_by_id("nonexistent")
        assert result is None

    async def test_save_update_existing(self, repository, sample_content):
        # Create initial resume
        resume = Resume(
            id="test-resume",
            user_id="test-user",
            profile_id="test-profile",
            template_id="test-template",
            title="Original Title",
            content=sample_content
        )
        await repository.save(resume)
        
        # Update the resume
        resume.update_title("Updated Title")
        await repository.save(resume)
        
        # Verify update
        retrieved = await repository.get_by_id("test-resume")
        assert retrieved.title == "Updated Title"
        
        # Verify only one resume exists
        all_resumes = await repository.get_by_user_id("test-user")
        assert len(all_resumes) == 1

    async def test_delete(self, repository, sample_resumes):
        assert await repository.exists("resume-1") is True
        
        await repository.delete("resume-1")
        
        assert await repository.exists("resume-1") is False
        assert await repository.get_by_id("resume-1") is None

    async def test_exists(self, repository, sample_resumes):
        assert await repository.exists("resume-1") is True
        assert await repository.exists("resume-2") is True
        assert await repository.exists("nonexistent") is False


class TestResumeRepositoryQueries:
    """Test query operations"""

    async def test_get_by_user_id(self, repository, sample_resumes):
        resumes = await repository.get_by_user_id("user-123")
        
        assert len(resumes) == 2
        # Should be ordered by updated_at desc
        assert resumes[0].id == "resume-1"  # More recent update
        assert resumes[1].id == "resume-2"

    async def test_get_by_user_id_pagination(self, repository, sample_resumes):
        # Test limit
        resumes = await repository.get_by_user_id("user-123", limit=1)
        assert len(resumes) == 1
        
        # Test offset
        resumes = await repository.get_by_user_id("user-123", limit=1, offset=1)
        assert len(resumes) == 1
        assert resumes[0].id == "resume-2"

    async def test_get_by_user_and_status(self, repository, sample_resumes):
        # Get completed resumes
        completed = await repository.get_by_user_and_status("user-123", ResumeStatus.COMPLETED)
        assert len(completed) == 1
        assert completed[0].status == ResumeStatus.COMPLETED
        
        # Get draft resumes
        drafts = await repository.get_by_user_and_status("user-123", ResumeStatus.DRAFT)
        assert len(drafts) == 1
        assert drafts[0].status == ResumeStatus.DRAFT
        
        # Get archived resumes for user-123 (should be empty)
        archived = await repository.get_by_user_and_status("user-123", ResumeStatus.ARCHIVED)
        assert len(archived) == 0

    async def test_get_favorites_by_user(self, repository, sample_resumes):
        favorites = await repository.get_favorites_by_user("user-123")
        
        assert len(favorites) == 1
        assert favorites[0].is_favorite is True
        assert favorites[0].id == "resume-1"

    async def test_get_recent_resumes(self, repository, sample_resumes):
        recent = await repository.get_recent_resumes("user-123", limit=1)
        
        assert len(recent) == 1
        assert recent[0].id == "resume-1"  # Most recently updated

    async def test_get_by_template_id(self, repository, sample_resumes):
        template_resumes = await repository.get_by_template_id("template-789")
        
        assert len(template_resumes) == 2  # resume-1 and resume-3
        # Should be ordered by created_at desc
        assert template_resumes[0].created_at >= template_resumes[1].created_at

    async def test_get_most_viewed(self, repository, sample_resumes):
        most_viewed = await repository.get_most_viewed("user-123")
        
        assert len(most_viewed) == 2
        # Should be ordered by view_count desc
        assert most_viewed[0].view_count >= most_viewed[1].view_count
        assert most_viewed[0].id == "resume-1"  # 15 views
        assert most_viewed[1].id == "resume-2"  # 8 views

    async def test_count_operations(self, repository, sample_resumes):
        # Count by user
        total_count = await repository.count_by_user("user-123")
        assert total_count == 2
        
        different_user_count = await repository.count_by_user("user-456")
        assert different_user_count == 1
        
        # Count by status
        completed_count = await repository.count_by_user_and_status("user-123", ResumeStatus.COMPLETED)
        assert completed_count == 1
        
        draft_count = await repository.count_by_user_and_status("user-123", ResumeStatus.DRAFT)
        assert draft_count == 1
        
        archived_count = await repository.count_by_user_and_status("user-123", ResumeStatus.ARCHIVED)
        assert archived_count == 0


class TestResumeRepositorySearch:
    """Test search functionality"""

    async def test_search_by_title(self, repository, sample_resumes):
        results = await repository.search_resumes("user-123", query="Senior")
        
        assert len(results) == 1
        assert "Senior" in results[0].title

    async def test_search_by_job_title(self, repository, sample_resumes):
        results = await repository.search_resumes("user-123", query="Product")
        
        assert len(results) == 1
        assert results[0].metadata.job_title == "Product Manager"

    async def test_search_by_company(self, repository, sample_resumes):
        results = await repository.search_resumes("user-123", query="Tech")
        
        assert len(results) == 1
        assert "Tech" in results[0].metadata.company

    async def test_search_by_status(self, repository, sample_resumes):
        results = await repository.search_resumes("user-123", status=ResumeStatus.COMPLETED)
        
        assert len(results) == 1
        assert results[0].status == ResumeStatus.COMPLETED

    async def test_search_by_template_id(self, repository, sample_resumes):
        results = await repository.search_resumes("user-123", template_id="template-789")
        
        assert len(results) == 1
        assert results[0].template_id == "template-789"

    async def test_search_by_favorite_status(self, repository, sample_resumes):
        favorites = await repository.search_resumes("user-123", is_favorite=True)
        assert len(favorites) == 1
        assert favorites[0].is_favorite is True
        
        non_favorites = await repository.search_resumes("user-123", is_favorite=False)
        assert len(non_favorites) == 1
        assert non_favorites[0].is_favorite is False

    async def test_search_by_date_range(self, repository, sample_resumes):
        # Search for resumes created after Jan 1, 2023
        created_after = datetime(2023, 1, 1, 15, 0, 0)  # After resume-1
        results = await repository.search_resumes("user-123", created_after=created_after)
        
        assert len(results) == 1
        assert results[0].id == "resume-2"
        
        # Search for resumes created before Jan 2, 2023 end of day
        created_before = datetime(2023, 1, 2, 23, 59, 59)
        results = await repository.search_resumes("user-123", created_before=created_before)
        
        assert len(results) == 2

    async def test_search_combined_filters(self, repository, sample_resumes):
        results = await repository.search_resumes(
            user_id="user-123",
            query="Engineer",
            status=ResumeStatus.COMPLETED,
            is_favorite=True
        )
        
        assert len(results) == 1
        assert results[0].id == "resume-1"

    async def test_search_pagination(self, repository, sample_resumes):
        # Test limit
        results = await repository.search_resumes("user-123", limit=1)
        assert len(results) == 1
        
        # Test offset
        results = await repository.search_resumes("user-123", limit=1, offset=1)
        assert len(results) == 1

    async def test_search_no_results(self, repository, sample_resumes):
        results = await repository.search_resumes("user-123", query="NonexistentQuery")
        assert len(results) == 0


class TestResumeRepositoryExportHistory:
    """Test export history functionality"""

    async def test_get_export_history(self, repository, sample_content):
        # Create resume with export history
        resume = Resume(
            id="resume-with-exports",
            user_id="test-user",
            profile_id="test-profile",
            template_id="test-template",
            title="Test Resume",
            content=sample_content
        )
        
        # Add export records
        export_time = datetime.utcnow()
        resume.add_export_record(
            format=ExportFormat.PDF,
            file_path="/tmp/resume.pdf",
            download_url="https://example.com/download",
            expires_at=export_time + timedelta(days=7)
        )
        
        resume.add_export_record(
            format=ExportFormat.JSON,
            file_path="/tmp/resume.json"
        )
        
        await repository.save(resume)
        
        # Get export history
        history = await repository.get_export_history("resume-with-exports")
        
        assert len(history) == 2
        assert history[0]["format"] == "pdf"
        assert history[1]["format"] == "json"

    async def test_get_export_history_nonexistent_resume(self, repository):
        history = await repository.get_export_history("nonexistent")
        assert len(history) == 0


class TestResumeRepositoryEdgeCases:
    """Test edge cases and error conditions"""

    async def test_empty_repository_operations(self, repository):
        # Test operations on empty repository
        assert await repository.get_by_id("any-id") is None
        assert await repository.get_by_user_id("any-user") == []
        assert await repository.get_favorites_by_user("any-user") == []
        assert await repository.count_by_user("any-user") == 0
        assert await repository.exists("any-id") is False
        
        # Delete non-existent resume (should not raise error)
        await repository.delete("nonexistent")

    async def test_multiple_users_isolation(self, repository, sample_content):
        # Create resumes for different users
        resume1 = Resume(
            id="user1-resume",
            user_id="user-1",
            profile_id="profile-1",
            template_id="template-1",
            title="User 1 Resume",
            content=sample_content
        )
        
        resume2 = Resume(
            id="user2-resume",
            user_id="user-2",
            profile_id="profile-2",
            template_id="template-1",
            title="User 2 Resume",
            content=sample_content
        )
        
        await repository.save(resume1)
        await repository.save(resume2)
        
        # Verify user isolation
        user1_resumes = await repository.get_by_user_id("user-1")
        user2_resumes = await repository.get_by_user_id("user-2")
        
        assert len(user1_resumes) == 1
        assert len(user2_resumes) == 1
        assert user1_resumes[0].id == "user1-resume"
        assert user2_resumes[0].id == "user2-resume"

    async def test_large_result_sets(self, repository, sample_content, sample_metadata):
        # Create many resumes
        for i in range(100):
            resume = Resume(
                id=f"resume-{i}",
                user_id="bulk-user",
                profile_id="profile-bulk",
                template_id="template-bulk",
                title=f"Resume {i}",
                content=sample_content,
                metadata=sample_metadata,
                view_count=i,
                created_at=datetime(2023, 1, 1) + timedelta(hours=i)
            )
            await repository.save(resume)
        
        # Test pagination works with large datasets
        first_page = await repository.get_by_user_id("bulk-user", limit=10, offset=0)
        second_page = await repository.get_by_user_id("bulk-user", limit=10, offset=10)
        
        assert len(first_page) == 10
        assert len(second_page) == 10
        assert first_page[0].id != second_page[0].id
        
        # Test count
        total_count = await repository.count_by_user("bulk-user")
        assert total_count == 100
        
        # Test most viewed
        most_viewed = await repository.get_most_viewed("bulk-user", limit=5)
        assert len(most_viewed) == 5
        assert most_viewed[0].view_count >= most_viewed[4].view_count