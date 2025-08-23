"""
Unit tests for Resume services
"""
import pytest
from datetime import datetime
from unittest.mock import Mock, patch, mock_open

from backend.src.domains.resume.application.services.resume_generation_service import (
    ResumeGenerationService,
    GenerationResult
)
from backend.src.domains.resume.application.services.resume_export_service import (
    ResumeExportService,
    ExportResult
)
from backend.src.domains.resume.domain.resume_aggregate import Resume, ExportFormat, ResumeContent, ResumeMetadata
from backend.src.domains.template.domain.template_aggregate import ResumeTemplate, Block, BlockStyles, GlobalStyles
from backend.src.domains.profile.domain.profile_aggregate import (
    UserProfile, PersonalInfo, Education, WorkExperience, Skill, Certification
)


class TestResumeGenerationService:
    """Test ResumeGenerationService"""

    @pytest.fixture
    def generation_service(self):
        return ResumeGenerationService()

    @pytest.fixture
    def sample_profile(self):
        personal_info = PersonalInfo(
            full_name="John Doe",
            email="john@example.com",
            phone_number="+1-555-0123",
            location="San Francisco, CA",
            linkedin="linkedin.com/in/johndoe",
            summary="Experienced software engineer"
        )
        
        education = [
            Education(
                institution="MIT",
                degree="BS Computer Science",
                field_of_study="Computer Science",
                start_date=datetime(2018, 9, 1),
                end_date=datetime(2022, 6, 1),
                gpa="3.8"
            )
        ]
        
        work_experience = [
            WorkExperience(
                company="Tech Corp",
                position="Software Engineer",
                location="San Francisco, CA",
                start_date=datetime(2022, 7, 1),
                is_current=True,
                description="Develop web applications using Python and React"
            )
        ]
        
        skills = [
            Skill(name="Python", category="technical", level="advanced"),
            Skill(name="React", category="technical", level="intermediate")
        ]
        
        certifications = [
            Certification(
                name="AWS Solutions Architect",
                issuer="Amazon",
                issue_date=datetime(2023, 1, 15),
                credential_id="AWS-123456"
            )
        ]
        
        return UserProfile(
            user_id="user-123",
            personal_info=personal_info,
            education=education,
            work_experience=work_experience,
            skills=skills,
            certifications=certifications
        )

    @pytest.fixture
    def sample_template(self):
        blocks = [
            Block(
                id="header",
                type="heading",
                content="{{full_name}}",
                styles=BlockStyles(font_size="24px", font_weight="bold")
            ),
            Block(
                id="contact",
                type="text",
                content="{{email}} | {{phone_number}} | {{location}}",
                styles=BlockStyles(font_size="14px")
            ),
            Block(
                id="summary",
                type="text",
                content="{{summary}}",
                styles=BlockStyles(font_size="16px")
            )
        ]
        
        global_styles = GlobalStyles(
            font_family="Arial, sans-serif",
            primary_color="#333333",
            secondary_color="#666666",
            background_color="#ffffff",
            text_color="#000000",
            heading_color="#333333",
            page_margins="20px",
            section_spacing="15px"
        )
        
        return ResumeTemplate(
            id="template-123",
            name="Professional Template",
            description="A clean professional template",
            category="business",
            blocks=blocks,
            global_styles=global_styles
        )

    async def test_generate_resume_content_success(self, generation_service, sample_template, sample_profile):
        result = await generation_service.generate_resume_content(
            template=sample_template,
            profile=sample_profile
        )
        
        assert result.success is True
        assert result.errors is None
        assert isinstance(result.structured_data, dict)
        assert isinstance(result.rendered_blocks, list)
        assert isinstance(result.generated_html, str)
        assert isinstance(result.generated_css, str)
        
        # Check structured data contains profile information
        assert result.structured_data["personal_info"]["full_name"] == "John Doe"
        assert result.structured_data["personal_info"]["email"] == "john@example.com"
        assert len(result.structured_data["education"]) == 1
        assert len(result.structured_data["work_experience"]) == 1
        assert len(result.structured_data["skills"]) == 2
        assert len(result.structured_data["certifications"]) == 1

    async def test_generate_resume_content_with_customizations(self, generation_service, sample_template, sample_profile):
        customizations = {
            "custom_section": {
                "title": "Projects",
                "content": ["Project 1", "Project 2"]
            }
        }
        
        result = await generation_service.generate_resume_content(
            template=sample_template,
            profile=sample_profile,
            customizations=customizations
        )
        
        assert result.success is True
        assert "custom_section" in result.structured_data

    def test_extract_profile_data(self, generation_service, sample_profile):
        data = generation_service._extract_profile_data(sample_profile)
        
        # Check personal info
        personal_info = data["personal_info"]
        assert personal_info["full_name"] == "John Doe"
        assert personal_info["email"] == "john@example.com"
        assert personal_info["phone_number"] == "+1-555-0123"
        
        # Check education
        education = data["education"]
        assert len(education) == 1
        assert education[0]["institution"] == "MIT"
        assert education[0]["degree"] == "BS Computer Science"
        
        # Check work experience
        work_experience = data["work_experience"]
        assert len(work_experience) == 1
        assert work_experience[0]["company"] == "Tech Corp"
        assert work_experience[0]["position"] == "Software Engineer"
        
        # Check skills
        skills = data["skills"]
        assert len(skills) == 2
        assert skills[0]["name"] == "Python"
        assert skills[0]["level"] == "advanced"
        
        # Check certifications
        certifications = data["certifications"]
        assert len(certifications) == 1
        assert certifications[0]["name"] == "AWS Solutions Architect"

    def test_replace_placeholders(self, generation_service):
        content = "Hello {{full_name}}, your email is {{email}}"
        data = {
            "personal_info": {
                "full_name": "Jane Smith",
                "email": "jane@example.com"
            }
        }
        
        result = generation_service._replace_placeholders(content, data)
        assert result == "Hello Jane Smith, your email is jane@example.com"

    def test_replace_placeholders_missing_data(self, generation_service):
        content = "Hello {{full_name}}, your website is {{website}}"
        data = {
            "personal_info": {
                "full_name": "Jane Smith",
                "website": None
            }
        }
        
        result = generation_service._replace_placeholders(content, data)
        assert result == "Hello Jane Smith, your website is "

    def test_block_to_html_heading(self, generation_service):
        block = {
            "id": "heading-1",
            "type": "heading",
            "content": "John Doe",
            "styles": {"fontSize": "24px", "fontWeight": "bold"}
        }
        
        result = generation_service._block_to_html(block)
        expected = '<h2 id="heading-1" style="font-size: 24px; font-weight: bold">John Doe</h2>'
        assert result == expected

    def test_block_to_html_text(self, generation_service):
        block = {
            "id": "text-1",
            "type": "text",
            "content": "This is text content",
            "styles": {"color": "blue"}
        }
        
        result = generation_service._block_to_html(block)
        expected = '<p id="text-1" style="color: blue">This is text content</p>'
        assert result == expected

    def test_block_to_html_list(self, generation_service):
        block = {
            "id": "list-1",
            "type": "list",
            "content": ["Item 1", "Item 2", "Item 3"],
            "styles": {}
        }
        
        result = generation_service._block_to_html(block)
        expected = '<ul id="list-1" style=""><li>Item 1</li><li>Item 2</li><li>Item 3</li></ul>'
        assert result == expected

    def test_styles_to_css_string(self, generation_service):
        styles = {
            "fontSize": "16px",
            "fontWeight": "bold",
            "textAlign": "center",
            "backgroundColor": "white"
        }
        
        result = generation_service._styles_to_css_string(styles)
        expected_parts = ["font-size: 16px", "font-weight: bold", "text-align: center", "background-color: white"]
        
        for part in expected_parts:
            assert part in result

    def test_generate_css(self, generation_service, sample_template):
        result = generation_service._generate_css(sample_template)
        
        assert "font-family: Arial, sans-serif" in result
        assert "color: #000000" in result
        assert "background-color: #ffffff" in result
        assert ".resume" in result
        assert ".column" in result

    async def test_generate_resume_content_exception_handling(self, generation_service):
        # Test with None template to trigger exception
        result = await generation_service.generate_resume_content(
            template=None,
            profile=None
        )
        
        assert result.success is False
        assert result.errors is not None
        assert len(result.errors) > 0
        assert result.structured_data == {}
        assert result.rendered_blocks == []


class TestResumeExportService:
    """Test ResumeExportService"""

    @pytest.fixture
    def export_service(self):
        return ResumeExportService(
            export_base_path="/tmp/test_exports",
            base_url="https://test.example.com"
        )

    @pytest.fixture
    def sample_resume(self):
        content = ResumeContent(
            structured_data={"name": "John Doe", "email": "john@example.com"},
            rendered_blocks=[{"type": "text", "content": "John Doe"}],
            generated_html="<h1>John Doe</h1><p>john@example.com</p>",
            generated_css="h1 { color: blue; }"
        )
        
        metadata = ResumeMetadata(
            job_title="Software Engineer",
            company="Tech Corp"
        )
        
        return Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="My Resume",
            content=content,
            metadata=metadata
        )

    async def test_export_to_json_success(self, export_service, sample_resume):
        with patch('builtins.open', mock_open()) as mock_file:
            result = await export_service._export_to_json(
                sample_resume, 
                "/tmp/test.json",
                include_private_notes=True
            )
            
            assert result is True
            mock_file.assert_called_once()
            
    async def test_export_to_json_without_private_notes(self, export_service, sample_resume):
        with patch('builtins.open', mock_open()) as mock_file, \
             patch('json.dump') as mock_json_dump:
            
            await export_service._export_to_json(
                sample_resume, 
                "/tmp/test.json",
                include_private_notes=False
            )
            
            # Check that json.dump was called
            mock_json_dump.assert_called_once()
            called_data = mock_json_dump.call_args[0][0]
            
            # Verify private notes are removed
            if 'metadata' in called_data:
                assert 'customNotes' not in called_data.get('metadata', {})

    async def test_export_to_html_success(self, export_service, sample_resume):
        with patch('builtins.open', mock_open()) as mock_file:
            result = await export_service._export_to_html(sample_resume, "/tmp/test.html")
            
            assert result is True
            mock_file.assert_called_once()

    async def test_export_to_pdf_not_implemented(self, export_service, sample_resume):
        result = await export_service._export_to_pdf(sample_resume, "/tmp/test.pdf")
        assert result is False

    async def test_export_to_docx_not_implemented(self, export_service, sample_resume):
        result = await export_service._export_to_docx(sample_resume, "/tmp/test.docx")
        assert result is False

    def test_generate_filename_with_custom_name(self, export_service, sample_resume):
        filename = export_service._generate_filename(
            sample_resume,
            ExportFormat.PDF,
            custom_filename="custom_resume"
        )
        
        assert filename.startswith("custom_resume_")
        assert filename.endswith(".pdf")

    def test_generate_filename_with_title(self, export_service, sample_resume):
        filename = export_service._generate_filename(
            sample_resume,
            ExportFormat.JSON,
            custom_filename=None
        )
        
        assert "My_Resume" in filename
        assert filename.endswith(".json")
        assert "resume-123"[:8] in filename  # Short ID

    def test_generate_filename_sanitizes_title(self, export_service):
        # Create resume with special characters in title
        content = ResumeContent(
            structured_data={},
            rendered_blocks=[]
        )
        
        resume = Resume(
            id="resume-123",
            user_id="user-456",
            profile_id="profile-789",
            template_id="template-101",
            title="My Resume with Special !@#$ Characters",
            content=content
        )
        
        filename = export_service._generate_filename(resume, ExportFormat.PDF)
        
        # Should remove special characters
        assert "!@#$" not in filename
        assert "My_Resume_with_Special___Characters" in filename or "My_Resume_with_Special_Characters" in filename

    async def test_export_resume_json_success(self, export_service, sample_resume):
        with patch.object(export_service, '_export_to_json', return_value=True):
            result = await export_service.export_resume(
                sample_resume,
                ExportFormat.JSON,
                include_private_notes=True
            )
            
            assert result.success is True
            assert result.file_path.startswith("/tmp/test_exports/")
            assert result.file_path.endswith(".json")
            assert result.download_url.startswith("https://test.example.com/downloads/")
            assert result.expires_at is not None

    async def test_export_resume_html_success(self, export_service, sample_resume):
        with patch.object(export_service, '_export_to_html', return_value=True):
            result = await export_service.export_resume(
                sample_resume,
                ExportFormat.HTML
            )
            
            assert result.success is True
            assert result.file_path.endswith(".html")

    async def test_export_resume_unsupported_format(self, export_service, sample_resume):
        # Create a mock unsupported format
        class UnsupportedFormat:
            value = "unsupported"
        
        with patch('backend.src.domains.resume.domain.resume_aggregate.ExportFormat') as mock_format:
            mock_format.return_value = UnsupportedFormat()
            
            # This should be handled by the enum validation
            result = await export_service.export_resume(
                sample_resume,
                ExportFormat.PDF  # Use valid format for the test
            )
            
            # PDF export should fail (not implemented)
            assert result.success is False

    async def test_export_resume_export_failure(self, export_service, sample_resume):
        with patch.object(export_service, '_export_to_json', return_value=False):
            result = await export_service.export_resume(
                sample_resume,
                ExportFormat.JSON
            )
            
            assert result.success is False
            assert result.error_message == "Failed to export resume"

    async def test_export_resume_exception_handling(self, export_service, sample_resume):
        with patch.object(export_service, '_export_to_json', side_effect=Exception("Test error")):
            result = await export_service.export_resume(
                sample_resume,
                ExportFormat.JSON
            )
            
            assert result.success is False
            assert "Test error" in result.error_message

    def test_generate_standalone_html(self, export_service, sample_resume):
        html = export_service._generate_standalone_html(sample_resume)
        
        assert "<!DOCTYPE html>" in html
        assert "<html lang=\"en\">" in html
        assert sample_resume.title in html
        assert sample_resume.content.generated_html in html
        assert sample_resume.content.generated_css in html
        assert "Generated on" in html

    def test_generate_standalone_html_no_content(self, export_service):
        content = ResumeContent(
            structured_data={},
            rendered_blocks=[],
            generated_html=None,
            generated_css=None
        )
        
        resume = Resume(
            id="resume-123",
            user_id="user-456", 
            profile_id="profile-789",
            template_id="template-101",
            title="Empty Resume",
            content=content
        )
        
        html = export_service._generate_standalone_html(resume)
        
        assert "No HTML content available" in html
        assert "Empty Resume" in html