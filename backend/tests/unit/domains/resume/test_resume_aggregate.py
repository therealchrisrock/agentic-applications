"""
Unit tests for Resume aggregate
"""
import pytest
from datetime import datetime
from unittest.mock import patch

from backend.src.domains.resume.domain.resume_aggregate import (
    Resume,
    ResumeStatus,
    ExportFormat,
    ResumeMetadata,
    ResumeContent,
    ExportRecord
)
from backend.src.domains.resume.domain.events import (
    ResumeGeneratedEvent,
    ResumeUpdatedEvent,
    ResumeExportedEvent,
    ResumeDeletedEvent
)


class TestResumeMetadata:
    """Test ResumeMetadata value object"""

    def test_create_empty_metadata(self):
        metadata = ResumeMetadata()
        assert metadata.job_title is None
        assert metadata.company is None
        assert metadata.job_description is None
        assert metadata.custom_notes is None
        assert metadata.target_industry is None
        assert metadata.experience_level is None

    def test_create_full_metadata(self):
        metadata = ResumeMetadata(
            job_title="Software Engineer",
            company="Tech Corp",
            job_description="Build awesome apps",
            custom_notes="Remember to highlight Python skills",
            target_industry="Technology",
            experience_level="mid"
        )
        assert metadata.job_title == "Software Engineer"
        assert metadata.company == "Tech Corp"
        assert metadata.job_description == "Build awesome apps"
        assert metadata.custom_notes == "Remember to highlight Python skills"
        assert metadata.target_industry == "Technology"
        assert metadata.experience_level == "mid"

    def test_to_dict_with_none_values(self):
        metadata = ResumeMetadata(job_title="Engineer", company=None)
        result = metadata.to_dict()
        assert result == {"jobTitle": "Engineer"}
        assert "company" not in result

    def test_to_dict_camel_case_conversion(self):
        metadata = ResumeMetadata(
            job_title="Engineer",
            target_industry="Tech",
            experience_level="senior"
        )
        result = metadata.to_dict()
        expected = {
            "jobTitle": "Engineer",
            "targetIndustry": "Tech",
            "experienceLevel": "senior"
        }
        assert result == expected


class TestResumeContent:
    """Test ResumeContent value object"""

    def test_create_resume_content(self):
        content = ResumeContent(
            structured_data={"name": "John Doe"},
            rendered_blocks=[{"type": "text", "content": "Hello"}],
            generated_html="<p>Hello</p>",
            generated_css="p { color: blue; }"
        )
        assert content.structured_data == {"name": "John Doe"}
        assert content.rendered_blocks == [{"type": "text", "content": "Hello"}]
        assert content.generated_html == "<p>Hello</p>"
        assert content.generated_css == "p { color: blue; }"

    def test_to_dict_camel_case(self):
        content = ResumeContent(
            structured_data={"test": "data"},
            rendered_blocks=[],
            generated_html="<html></html>"
        )
        result = content.to_dict()
        expected = {
            "structuredData": {"test": "data"},
            "renderedBlocks": [],
            "generatedHtml": "<html></html>"
        }
        assert result == expected


class TestExportRecord:
    """Test ExportRecord value object"""

    def test_create_export_record(self):
        exported_at = datetime.utcnow()
        expires_at = datetime.utcnow()
        
        record = ExportRecord(
            format=ExportFormat.PDF,
            exported_at=exported_at,
            file_path="/tmp/resume.pdf",
            download_url="https://example.com/download",
            expires_at=expires_at
        )
        
        assert record.format == ExportFormat.PDF
        assert record.exported_at == exported_at
        assert record.file_path == "/tmp/resume.pdf"
        assert record.download_url == "https://example.com/download"
        assert record.expires_at == expires_at

    def test_to_dict_with_datetime_conversion(self):
        exported_at = datetime(2023, 1, 1, 12, 0, 0)
        
        record = ExportRecord(
            format=ExportFormat.JSON,
            exported_at=exported_at,
            file_path="/tmp/resume.json"
        )
        
        result = record.to_dict()
        assert result["format"] == "json"
        assert result["exportedAt"] == "2023-01-01T12:00:00"
        assert result["filePath"] == "/tmp/resume.json"
        assert "downloadUrl" not in result
        assert "expiresAt" not in result


class TestResumeAggregate:
    """Test Resume aggregate root"""

    @pytest.fixture
    def sample_content(self):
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
    def sample_metadata(self):
        return ResumeMetadata(
            job_title="Software Engineer",
            company="Tech Corp",
            target_industry="Technology"
        )

    def test_create_resume_aggregate(self, sample_content, sample_metadata):
        resume = Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="My Resume",
            content=sample_content,
            status=ResumeStatus.DRAFT,
            metadata=sample_metadata
        )
        
        assert resume.id == "resume-123"
        assert resume.user_id == "user-456"
        assert resume.profile_id == "profile-789"
        assert resume.template_id == "template-101"
        assert resume.title == "My Resume"
        assert resume.content == sample_content
        assert resume.status == ResumeStatus.DRAFT
        assert resume.metadata == sample_metadata
        assert resume.is_favorite is False
        assert resume.view_count == 0
        assert resume.export_history == []

    def test_create_resume_factory_method(self, sample_metadata):
        with patch.object(Resume, '_generate_id', return_value='resume-abc'):
            resume = Resume.create(
                user_id="user-123",
                profile_id="profile-456",
                template_id="template-789",
                title="Software Engineer Resume",
                structured_data={"name": "Jane Doe"},
                rendered_blocks=[{"type": "text", "content": "Jane Doe"}],
                metadata=sample_metadata,
                generated_html="<p>Jane Doe</p>"
            )
        
        assert resume.id == "resume-abc"
        assert resume.user_id == "user-123"
        assert resume.title == "Software Engineer Resume"
        assert resume.status == ResumeStatus.DRAFT
        assert resume.content.structured_data == {"name": "Jane Doe"}
        
        # Check domain event was raised
        events = resume.get_domain_events()
        assert len(events) == 1
        assert isinstance(events[0], ResumeGeneratedEvent)
        assert events[0].aggregate_id == "resume-abc"
        assert events[0].user_id == "user-123"

    def test_validate_title_empty(self, sample_content):
        with pytest.raises(ValueError, match="Resume title cannot be empty"):
            Resume(
                id="resume-123",
                user_id="user-456",
                profile_id="profile-789",
                template_id="template-101",
                title="",
                content=sample_content
            )

    def test_validate_title_too_long(self, sample_content):
        long_title = "x" * 201
        with pytest.raises(ValueError, match="Resume title cannot exceed 200 characters"):
            Resume(
                id="resume-123",
                user_id="user-456",
                profile_id="profile-789",
                template_id="template-101",
                title=long_title,
                content=sample_content
            )

    def test_update_content(self, sample_content):
        resume = Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="My Resume",
            content=sample_content
        )
        
        new_data = {"name": "Jane Smith"}
        resume.update_content(structured_data=new_data)
        
        assert resume.content.structured_data == new_data
        assert resume.content.rendered_blocks == sample_content.rendered_blocks  # Unchanged
        
        # Check event was raised
        events = resume.get_domain_events()
        assert len(events) == 1
        assert isinstance(events[0], ResumeUpdatedEvent)

    def test_update_metadata(self, sample_content):
        resume = Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="My Resume",
            content=sample_content
        )
        
        resume.update_metadata(
            job_title="Senior Engineer",
            company="Big Tech",
            target_industry="AI"
        )
        
        assert resume.metadata.job_title == "Senior Engineer"
        assert resume.metadata.company == "Big Tech"
        assert resume.metadata.target_industry == "AI"
        
        # Check event was raised
        events = resume.get_domain_events()
        assert len(events) == 1
        assert isinstance(events[0], ResumeUpdatedEvent)

    def test_update_title(self, sample_content):
        resume = Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="Old Title",
            content=sample_content
        )
        
        resume.update_title("New Amazing Title")
        
        assert resume.title == "New Amazing Title"
        
        # Check event was raised
        events = resume.get_domain_events()
        assert len(events) == 1
        assert isinstance(events[0], ResumeUpdatedEvent)
        assert events[0].old_title == "Old Title"
        assert events[0].new_title == "New Amazing Title"

    def test_mark_as_completed(self, sample_content):
        resume = Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="My Resume",
            content=sample_content,
            status=ResumeStatus.DRAFT
        )
        
        resume.mark_as_completed()
        
        assert resume.status == ResumeStatus.COMPLETED
        
        # Check event was raised
        events = resume.get_domain_events()
        assert len(events) == 1
        assert isinstance(events[0], ResumeUpdatedEvent)

    def test_archive_resume(self, sample_content):
        resume = Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="My Resume",
            content=sample_content,
            status=ResumeStatus.COMPLETED
        )
        
        resume.archive()
        
        assert resume.status == ResumeStatus.ARCHIVED

    def test_unarchive_resume(self, sample_content):
        resume = Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="My Resume",
            content=sample_content,
            status=ResumeStatus.ARCHIVED
        )
        
        resume.unarchive()
        
        assert resume.status == ResumeStatus.DRAFT

    def test_toggle_favorite(self, sample_content):
        resume = Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="My Resume",
            content=sample_content,
            is_favorite=False
        )
        
        resume.toggle_favorite()
        assert resume.is_favorite is True
        
        resume.toggle_favorite()
        assert resume.is_favorite is False

    def test_increment_view_count(self, sample_content):
        resume = Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="My Resume",
            content=sample_content,
            view_count=5
        )
        
        resume.increment_view_count()
        assert resume.view_count == 6
        
        resume.increment_view_count()
        assert resume.view_count == 7

    def test_add_export_record(self, sample_content):
        resume = Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="My Resume",
            content=sample_content
        )
        
        expires_at = datetime.utcnow()
        resume.add_export_record(
            format=ExportFormat.PDF,
            file_path="/tmp/resume.pdf",
            download_url="https://example.com/download",
            expires_at=expires_at
        )
        
        assert len(resume.export_history) == 1
        record = resume.export_history[0]
        assert record.format == ExportFormat.PDF
        assert record.file_path == "/tmp/resume.pdf"
        assert record.download_url == "https://example.com/download"
        assert record.expires_at == expires_at
        
        # Check event was raised
        events = resume.get_domain_events()
        assert len(events) == 1
        assert isinstance(events[0], ResumeExportedEvent)
        assert events[0].format == "pdf"

    def test_delete_resume(self, sample_content):
        resume = Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="My Resume",
            content=sample_content
        )
        
        resume.delete()
        
        # Check event was raised
        events = resume.get_domain_events()
        assert len(events) == 1
        assert isinstance(events[0], ResumeDeletedEvent)
        assert events[0].aggregate_id == "resume-123"
        assert events[0].user_id == "user-456"
        assert events[0].title == "My Resume"

    def test_to_dict_conversion(self, sample_content, sample_metadata):
        created_at = datetime(2023, 1, 1, 12, 0, 0)
        updated_at = datetime(2023, 1, 2, 12, 0, 0)
        
        resume = Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="My Resume",
            content=sample_content,
            status=ResumeStatus.COMPLETED,
            metadata=sample_metadata,
            is_favorite=True,
            view_count=42,
            created_at=created_at,
            updated_at=updated_at
        )
        
        result = resume.to_dict()
        
        expected = {
            'id': 'resume-123',
            'userId': 'user-456',
            'profileId': 'profile-789',
            'templateId': 'template-101',
            'title': 'My Resume',
            'content': sample_content.to_dict(),
            'status': 'completed',
            'metadata': sample_metadata.to_dict(),
            'exportHistory': [],
            'isFavorite': True,
            'viewCount': 42,
            'createdAt': '2023-01-01T12:00:00',
            'updatedAt': '2023-01-02T12:00:00'
        }
        
        assert result == expected

    def test_view_count_non_negative(self, sample_content):
        resume = Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="My Resume",
            content=sample_content,
            view_count=-5  # Negative value should be corrected
        )
        
        assert resume.view_count == 0