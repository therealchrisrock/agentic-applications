"""
Unit tests for Resume command handlers
"""
import pytest
from datetime import datetime
from unittest.mock import Mock, AsyncMock, patch

from backend.src.domains.resume.application.handlers.resume_command_handler import ResumeCommandHandler
from backend.src.domains.resume.application.commands.resume_commands import (
    GenerateResumeCommand,
    UpdateResumeCommand,
    UpdateResumeMetadataCommand,
    UpdateResumeTitleCommand,
    ChangeResumeStatusCommand,
    ToggleResumeFavoriteCommand,
    ExportResumeCommand,
    DeleteResumeCommand,
    CloneResumeCommand,
    ShareResumeCommand,
    RegenerateResumeCommand
)
from backend.src.domains.resume.domain.resume_aggregate import Resume, ResumeStatus, ExportFormat, ResumeContent, ResumeMetadata
from backend.src.domains.template.domain.template_aggregate import ResumeTemplate, Block, BlockStyles, GlobalStyles
from backend.src.domains.profile.domain.profile_aggregate import UserProfile, PersonalInfo
from backend.src.domains.resume.application.dtos.resume_dto import ResumeGenerationResultDto, ResumeExportResultDto
from backend.src.domains.resume.application.services.resume_generation_service import GenerationResult
from backend.src.domains.resume.application.services.resume_export_service import ExportResult


class TestResumeCommandHandler:
    """Test ResumeCommandHandler"""

    @pytest.fixture
    def mock_resume_repository(self):
        return AsyncMock()

    @pytest.fixture
    def mock_template_repository(self):
        return AsyncMock()

    @pytest.fixture
    def mock_profile_repository(self):
        return AsyncMock()

    @pytest.fixture
    def mock_generation_service(self):
        return AsyncMock()

    @pytest.fixture
    def mock_export_service(self):
        return AsyncMock()

    @pytest.fixture
    def command_handler(
        self, 
        mock_resume_repository,
        mock_template_repository,
        mock_profile_repository,
        mock_generation_service,
        mock_export_service
    ):
        return ResumeCommandHandler(
            resume_repository=mock_resume_repository,
            template_repository=mock_template_repository,
            profile_repository=mock_profile_repository,
            generation_service=mock_generation_service,
            export_service=mock_export_service
        )

    @pytest.fixture
    def sample_template(self):
        blocks = [
            Block(
                id="header",
                type="heading",
                content="{{full_name}}",
                styles=BlockStyles(font_size="24px")
            )
        ]
        
        global_styles = GlobalStyles(
            font_family="Arial",
            primary_color="#333",
            secondary_color="#666",
            background_color="#fff",
            text_color="#000",
            heading_color="#333",
            page_margins="20px",
            section_spacing="15px"
        )
        
        return ResumeTemplate(
            id="template-123",
            name="Professional Template",
            description="A professional template",
            category="business",
            blocks=blocks,
            global_styles=global_styles
        )

    @pytest.fixture
    def sample_profile(self):
        personal_info = PersonalInfo(full_name="John Doe", email="john@example.com")
        return UserProfile(user_id="user-123", personal_info=personal_info)

    @pytest.fixture
    def sample_resume(self):
        content = ResumeContent(
            structured_data={"name": "John Doe"},
            rendered_blocks=[{"type": "text", "content": "John Doe"}],
            generated_html="<p>John Doe</p>",
            generated_css="p { color: blue; }"
        )
        
        metadata = ResumeMetadata(job_title="Engineer", company="Tech Corp")
        
        return Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="My Resume",
            content=content,
            metadata=metadata
        )


class TestGenerateResumeCommand:
    """Test GenerateResumeCommand handling"""

    async def test_handle_generate_resume_success(
        self, 
        command_handler, 
        mock_template_repository,
        mock_profile_repository,
        mock_generation_service,
        mock_resume_repository,
        sample_template,
        sample_profile
    ):
        # Setup mocks
        mock_template_repository.get_by_id.return_value = sample_template
        mock_profile_repository.get_by_id.return_value = sample_profile
        
        generation_result = GenerationResult(
            success=True,
            structured_data={"name": "John Doe"},
            rendered_blocks=[{"type": "text", "content": "John Doe"}],
            generated_html="<p>John Doe</p>",
            generated_css="p { color: blue; }"
        )
        mock_generation_service.generate_resume_content.return_value = generation_result
        
        command = GenerateResumeCommand(
            user_id="user-123",
            profile_id="profile-456",
            template_id="template-789",
            title="Software Engineer Resume",
            job_title="Software Engineer"
        )
        
        with patch.object(Resume, '_generate_id', return_value='resume-abc'):
            result = await command_handler.handle_generate_resume(command)
        
        assert result.success is True
        assert result.resume_id == "resume-abc"
        assert result.message == "Resume generated successfully"
        assert result.preview_data is not None
        
        # Verify repository calls
        mock_template_repository.get_by_id.assert_called_once_with("template-789")
        mock_profile_repository.get_by_id.assert_called_once_with("profile-456")
        mock_resume_repository.save.assert_called_once()

    async def test_handle_generate_resume_template_not_found(
        self,
        command_handler,
        mock_template_repository,
        mock_profile_repository
    ):
        mock_template_repository.get_by_id.return_value = None
        
        command = GenerateResumeCommand(
            user_id="user-123",
            profile_id="profile-456",
            template_id="nonexistent",
            title="Test Resume"
        )
        
        result = await command_handler.handle_generate_resume(command)
        
        assert result.success is False
        assert result.message == "Template not found"
        assert "Template not found" in result.errors

    async def test_handle_generate_resume_profile_not_found(
        self,
        command_handler,
        mock_template_repository,
        mock_profile_repository,
        sample_template
    ):
        mock_template_repository.get_by_id.return_value = sample_template
        mock_profile_repository.get_by_id.return_value = None
        
        command = GenerateResumeCommand(
            user_id="user-123",
            profile_id="nonexistent",
            template_id="template-123",
            title="Test Resume"
        )
        
        result = await command_handler.handle_generate_resume(command)
        
        assert result.success is False
        assert result.message == "Profile not found"

    async def test_handle_generate_resume_generation_failure(
        self,
        command_handler,
        mock_template_repository,
        mock_profile_repository,
        mock_generation_service,
        sample_template,
        sample_profile
    ):
        mock_template_repository.get_by_id.return_value = sample_template
        mock_profile_repository.get_by_id.return_value = sample_profile
        
        generation_result = GenerationResult(
            success=False,
            structured_data={},
            rendered_blocks=[],
            errors=["Generation failed"]
        )
        mock_generation_service.generate_resume_content.return_value = generation_result
        
        command = GenerateResumeCommand(
            user_id="user-123",
            profile_id="profile-456",
            template_id="template-789",
            title="Test Resume"
        )
        
        result = await command_handler.handle_generate_resume(command)
        
        assert result.success is False
        assert result.message == "Failed to generate resume content"
        assert result.errors == ["Generation failed"]


class TestUpdateResumeCommands:
    """Test update resume command handling"""

    async def test_handle_update_resume(
        self,
        command_handler,
        mock_resume_repository,
        sample_resume
    ):
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        command = UpdateResumeCommand(
            resume_id="resume-123",
            user_id="user-456",
            structured_data={"updated": "data"}
        )
        
        result = await command_handler.handle_update_resume(command)
        
        assert result is True
        mock_resume_repository.get_by_id.assert_called_once_with("resume-123")
        mock_resume_repository.save.assert_called_once()

    async def test_handle_update_resume_not_found(
        self,
        command_handler,
        mock_resume_repository
    ):
        mock_resume_repository.get_by_id.return_value = None
        
        command = UpdateResumeCommand(
            resume_id="nonexistent",
            user_id="user-456",
            structured_data={"data": "test"}
        )
        
        result = await command_handler.handle_update_resume(command)
        assert result is False

    async def test_handle_update_resume_wrong_user(
        self,
        command_handler,
        mock_resume_repository,
        sample_resume
    ):
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        command = UpdateResumeCommand(
            resume_id="resume-123",
            user_id="wrong-user",  # Different from sample_resume.user_id
            structured_data={"data": "test"}
        )
        
        result = await command_handler.handle_update_resume(command)
        assert result is False

    async def test_handle_update_resume_metadata(
        self,
        command_handler,
        mock_resume_repository,
        sample_resume
    ):
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        command = UpdateResumeMetadataCommand(
            resume_id="resume-123",
            user_id="user-456",
            job_title="Senior Engineer",
            company="New Company"
        )
        
        result = await command_handler.handle_update_resume_metadata(command)
        
        assert result is True
        mock_resume_repository.save.assert_called_once()

    async def test_handle_update_resume_title(
        self,
        command_handler,
        mock_resume_repository,
        sample_resume
    ):
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        command = UpdateResumeTitleCommand(
            resume_id="resume-123",
            user_id="user-456",
            title="New Amazing Title"
        )
        
        result = await command_handler.handle_update_resume_title(command)
        
        assert result is True
        assert sample_resume.title == "New Amazing Title"
        mock_resume_repository.save.assert_called_once()


class TestResumeStatusCommands:
    """Test resume status change commands"""

    async def test_handle_change_resume_status_to_completed(
        self,
        command_handler,
        mock_resume_repository,
        sample_resume
    ):
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        command = ChangeResumeStatusCommand(
            resume_id="resume-123",
            user_id="user-456",
            status="completed"
        )
        
        result = await command_handler.handle_change_resume_status(command)
        
        assert result is True
        assert sample_resume.status == ResumeStatus.COMPLETED
        mock_resume_repository.save.assert_called_once()

    async def test_handle_change_resume_status_to_archived(
        self,
        command_handler,
        mock_resume_repository,
        sample_resume
    ):
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        command = ChangeResumeStatusCommand(
            resume_id="resume-123",
            user_id="user-456",
            status="archived"
        )
        
        result = await command_handler.handle_change_resume_status(command)
        
        assert result is True
        assert sample_resume.status == ResumeStatus.ARCHIVED

    async def test_handle_toggle_resume_favorite(
        self,
        command_handler,
        mock_resume_repository,
        sample_resume
    ):
        initial_favorite = sample_resume.is_favorite
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        command = ToggleResumeFavoriteCommand(
            resume_id="resume-123",
            user_id="user-456"
        )
        
        result = await command_handler.handle_toggle_resume_favorite(command)
        
        assert result is True
        assert sample_resume.is_favorite != initial_favorite
        mock_resume_repository.save.assert_called_once()


class TestExportResumeCommand:
    """Test export resume command"""

    async def test_handle_export_resume_success(
        self,
        command_handler,
        mock_resume_repository,
        mock_export_service,
        sample_resume
    ):
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        export_result = ExportResult(
            success=True,
            file_path="/tmp/resume.pdf",
            download_url="https://example.com/download",
            expires_at=datetime.utcnow()
        )
        mock_export_service.export_resume.return_value = export_result
        
        command = ExportResumeCommand(
            resume_id="resume-123",
            user_id="user-456",
            format="pdf"
        )
        
        result = await command_handler.handle_export_resume(command)
        
        assert result.success is True
        assert result.format == "pdf"
        assert result.file_path == "/tmp/resume.pdf"
        mock_resume_repository.save.assert_called_once()  # For adding export record

    async def test_handle_export_resume_not_found(
        self,
        command_handler,
        mock_resume_repository
    ):
        mock_resume_repository.get_by_id.return_value = None
        
        command = ExportResumeCommand(
            resume_id="nonexistent",
            user_id="user-456",
            format="pdf"
        )
        
        result = await command_handler.handle_export_resume(command)
        
        assert result.success is False
        assert result.error_message == "Resume not found or access denied"

    async def test_handle_export_resume_invalid_format(
        self,
        command_handler,
        mock_resume_repository,
        sample_resume
    ):
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        command = ExportResumeCommand(
            resume_id="resume-123",
            user_id="user-456",
            format="invalid_format"
        )
        
        result = await command_handler.handle_export_resume(command)
        
        assert result.success is False
        assert result.error_message == "Invalid export format"


class TestDeleteResumeCommand:
    """Test delete resume command"""

    async def test_handle_delete_resume_success(
        self,
        command_handler,
        mock_resume_repository,
        sample_resume
    ):
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        command = DeleteResumeCommand(
            resume_id="resume-123",
            user_id="user-456"
        )
        
        result = await command_handler.handle_delete_resume(command)
        
        assert result is True
        mock_resume_repository.delete.assert_called_once_with("resume-123")

    async def test_handle_delete_resume_not_found(
        self,
        command_handler,
        mock_resume_repository
    ):
        mock_resume_repository.get_by_id.return_value = None
        
        command = DeleteResumeCommand(
            resume_id="nonexistent",
            user_id="user-456"
        )
        
        result = await command_handler.handle_delete_resume(command)
        assert result is False


class TestCloneResumeCommand:
    """Test clone resume command"""

    async def test_handle_clone_resume_success(
        self,
        command_handler,
        mock_resume_repository,
        sample_resume
    ):
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        command = CloneResumeCommand(
            source_resume_id="resume-123",
            user_id="user-456",
            new_title="Cloned Resume",
            clone_metadata=True
        )
        
        with patch.object(Resume, '_generate_id', return_value='cloned-resume-456'):
            result = await command_handler.handle_clone_resume(command)
        
        assert result == "cloned-resume-456"
        mock_resume_repository.save.assert_called_once()

    async def test_handle_clone_resume_not_found(
        self,
        command_handler,
        mock_resume_repository
    ):
        mock_resume_repository.get_by_id.return_value = None
        
        command = CloneResumeCommand(
            source_resume_id="nonexistent",
            user_id="user-456",
            new_title="Cloned Resume"
        )
        
        result = await command_handler.handle_clone_resume(command)
        assert result is None


class TestShareResumeCommand:
    """Test share resume command"""

    async def test_handle_share_resume_success(
        self,
        command_handler,
        mock_resume_repository,
        sample_resume
    ):
        initial_view_count = sample_resume.view_count
        mock_resume_repository.get_by_id.return_value = sample_resume
        
        command = ShareResumeCommand(
            resume_id="resume-123",
            user_id="user-456",
            share_method="email",
            shared_with="recruiter@company.com"
        )
        
        result = await command_handler.handle_share_resume(command)
        
        assert result is True
        assert sample_resume.view_count == initial_view_count + 1
        mock_resume_repository.save.assert_called_once()


class TestRegenerateResumeCommand:
    """Test regenerate resume command"""

    async def test_handle_regenerate_resume_success(
        self,
        command_handler,
        mock_resume_repository,
        mock_template_repository,
        mock_profile_repository,
        mock_generation_service,
        sample_resume,
        sample_template,
        sample_profile
    ):
        mock_resume_repository.get_by_id.return_value = sample_resume
        mock_template_repository.get_by_id.return_value = sample_template
        mock_profile_repository.get_by_id.return_value = sample_profile
        
        generation_result = GenerationResult(
            success=True,
            structured_data={"regenerated": "data"},
            rendered_blocks=[{"type": "text", "content": "regenerated"}],
            generated_html="<p>regenerated</p>",
            generated_css="p { color: green; }"
        )
        mock_generation_service.generate_resume_content.return_value = generation_result
        
        command = RegenerateResumeCommand(
            resume_id="resume-123",
            user_id="user-456",
            preserve_customizations=True
        )
        
        result = await command_handler.handle_regenerate_resume(command)
        
        assert result.success is True
        assert result.message == "Resume regenerated successfully"
        mock_resume_repository.save.assert_called_once()

    async def test_handle_regenerate_resume_not_found(
        self,
        command_handler,
        mock_resume_repository
    ):
        mock_resume_repository.get_by_id.return_value = None
        
        command = RegenerateResumeCommand(
            resume_id="nonexistent",
            user_id="user-456"
        )
        
        result = await command_handler.handle_regenerate_resume(command)
        
        assert result.success is False
        assert result.message == "Resume not found or access denied"

    async def test_handle_regenerate_resume_with_different_template(
        self,
        command_handler,
        mock_resume_repository,
        mock_template_repository,
        mock_profile_repository,
        mock_generation_service,
        sample_resume,
        sample_template,
        sample_profile
    ):
        mock_resume_repository.get_by_id.return_value = sample_resume
        mock_template_repository.get_by_id.return_value = sample_template
        mock_profile_repository.get_by_id.return_value = sample_profile
        
        generation_result = GenerationResult(
            success=True,
            structured_data={"new_template": "data"},
            rendered_blocks=[],
            generated_html="<p>new template</p>",
            generated_css="p { color: red; }"
        )
        mock_generation_service.generate_resume_content.return_value = generation_result
        
        command = RegenerateResumeCommand(
            resume_id="resume-123",
            user_id="user-456",
            template_id="new-template-456",  # Different template
            preserve_customizations=False
        )
        
        result = await command_handler.handle_regenerate_resume(command)
        
        assert result.success is True
        # Should use the new template ID, not the original
        mock_template_repository.get_by_id.assert_called_once_with("new-template-456")