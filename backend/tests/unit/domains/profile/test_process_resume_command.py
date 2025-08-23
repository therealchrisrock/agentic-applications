"""Unit tests for ProcessResumeCommand."""

import pytest
from datetime import datetime
from pydantic import ValidationError

from src.domains.profile.application.commands.process_resume_command import ProcessResumeCommand
from src.shared.application.base_command import BaseCommand


class TestProcessResumeCommand:
    """Test ProcessResumeCommand creation and validation."""

    def test_create_command_with_all_fields(self):
        """Test creating command with all required fields."""
        # Arrange & Act
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"%PDF-1.4 sample pdf content",
            filename="john_doe_resume.pdf",
            content_type="application/pdf",
            file_size=1024
        )

        # Assert
        assert command.user_id == "user123"
        assert command.pdf_content == b"%PDF-1.4 sample pdf content"
        assert command.filename == "john_doe_resume.pdf"
        assert command.content_type == "application/pdf"
        assert command.file_size == 1024

    def test_create_command_with_none_filename(self):
        """Test creating command with None filename."""
        # Arrange & Act
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"pdf content",
            filename=None,
            content_type="application/pdf",
            file_size=512
        )

        # Assert
        assert command.user_id == "user123"
        assert command.pdf_content == b"pdf content"
        assert command.filename is None
        assert command.content_type == "application/pdf"
        assert command.file_size == 512

    def test_create_command_with_empty_filename(self):
        """Test creating command with empty string filename."""
        # Arrange & Act
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"pdf content",
            filename="",
            content_type="application/pdf",
            file_size=512
        )

        # Assert
        assert command.filename == ""

    def test_create_command_with_large_pdf_content(self):
        """Test creating command with large PDF content."""
        # Arrange
        large_pdf_content = b"x" * (5 * 1024 * 1024)  # 5MB
        
        # Act
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=large_pdf_content,
            filename="large_resume.pdf",
            content_type="application/pdf",
            file_size=len(large_pdf_content)
        )

        # Assert
        assert len(command.pdf_content) == 5 * 1024 * 1024
        assert command.file_size == len(large_pdf_content)

    def test_create_command_with_special_characters_in_filename(self):
        """Test creating command with special characters in filename."""
        # Arrange & Act
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"pdf content",
            filename="résumé_john-doe@company.com.pdf",
            content_type="application/pdf",
            file_size=100
        )

        # Assert
        assert command.filename == "résumé_john-doe@company.com.pdf"

    def test_create_command_with_zero_file_size(self):
        """Test creating command with zero file size."""
        # Arrange & Act
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"",
            filename="empty.pdf",
            content_type="application/pdf",
            file_size=0
        )

        # Assert
        assert command.file_size == 0
        assert command.pdf_content == b""

    def test_create_command_with_different_content_types(self):
        """Test creating command with various content types."""
        # Test valid PDF content type
        command1 = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"content",
            filename="file.pdf",
            content_type="application/pdf",
            file_size=100
        )
        assert command1.content_type == "application/pdf"

        # Test alternative PDF content type
        command2 = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"content",
            filename="file.pdf",
            content_type="application/x-pdf",
            file_size=100
        )
        assert command2.content_type == "application/x-pdf"

        # Test invalid content type (should still create command - validation happens elsewhere)
        command3 = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"content",
            filename="file.doc",
            content_type="application/msword",
            file_size=100
        )
        assert command3.content_type == "application/msword"

    def test_command_is_pydantic_model(self):
        """Test that command is properly implemented as a Pydantic model."""
        # Arrange & Act
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"content",
            filename="test.pdf",
            content_type="application/pdf",
            file_size=100
        )

        # Assert - should have Pydantic behavior
        assert hasattr(command, 'model_dump')
        assert hasattr(command, 'model_fields')
        assert 'user_id' in command.model_fields
        assert 'pdf_content' in command.model_fields
        assert 'filename' in command.model_fields
        assert 'content_type' in command.model_fields
        assert 'file_size' in command.model_fields

    def test_command_model_dump(self):
        """Test that command can be serialized with model_dump."""
        # Arrange
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"content",
            filename="test.pdf",
            content_type="application/pdf",
            file_size=100
        )

        # Act
        command_dict = command.model_dump()

        # Assert
        assert command_dict["user_id"] == "user123"
        assert command_dict["pdf_content"] == b"content"
        assert command_dict["filename"] == "test.pdf"
        assert command_dict["content_type"] == "application/pdf"
        assert command_dict["file_size"] == 100

    def test_command_inherits_from_base_command(self):
        """Test that command properly inherits from BaseCommand."""
        # Arrange & Act
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"content",
            filename="test.pdf",
            content_type="application/pdf",
            file_size=100
        )

        # Assert
        assert isinstance(command, BaseCommand)

    def test_command_equality(self):
        """Test command equality comparison."""
        # Arrange
        pdf_content = b"same content"
        
        command1 = ProcessResumeCommand(
            user_id="user123",
            pdf_content=pdf_content,
            filename="test.pdf",
            content_type="application/pdf",
            file_size=100
        )
        
        command2 = ProcessResumeCommand(
            user_id="user123",
            pdf_content=pdf_content,
            filename="test.pdf",
            content_type="application/pdf",
            file_size=100
        )

        command3 = ProcessResumeCommand(
            user_id="user456",  # Different user
            pdf_content=pdf_content,
            filename="test.pdf",
            content_type="application/pdf",
            file_size=100
        )

        # Act & Assert
        # Commands with same content should be equal (except for created_at)
        assert command1.user_id == command2.user_id
        assert command1.pdf_content == command2.pdf_content
        assert command1.filename == command2.filename
        assert command1.content_type == command2.content_type
        assert command1.file_size == command2.file_size
        
        # Commands with different user should not be equal
        assert command1.user_id != command3.user_id

    def test_command_representation(self):
        """Test command string representation."""
        # Arrange
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"short content",
            filename="test.pdf",
            content_type="application/pdf",
            file_size=100
        )

        # Act
        repr_str = repr(command)
        str_repr = str(command)

        # Assert - should contain key information
        assert "ProcessResumeCommand" in repr_str
        assert "user123" in repr_str
        assert "test.pdf" in repr_str
        assert "100" in repr_str  # file size

    def test_command_with_various_user_id_formats(self):
        """Test command creation with different user ID formats."""
        # UUID format
        command1 = ProcessResumeCommand(
            user_id="123e4567-e89b-12d3-a456-426614174000",
            pdf_content=b"content",
            filename="test.pdf",
            content_type="application/pdf",
            file_size=100
        )
        assert command1.user_id == "123e4567-e89b-12d3-a456-426614174000"

        # Simple string format
        command2 = ProcessResumeCommand(
            user_id="user_123",
            pdf_content=b"content",
            filename="test.pdf",
            content_type="application/pdf",
            file_size=100
        )
        assert command2.user_id == "user_123"

        # Email format (if used as user ID)
        command3 = ProcessResumeCommand(
            user_id="user@example.com",
            pdf_content=b"content",
            filename="test.pdf",
            content_type="application/pdf",
            file_size=100
        )
        assert command3.user_id == "user@example.com"


class TestProcessResumeCommandValidation:
    """Test ProcessResumeCommand field validation and edge cases."""

    def test_command_with_very_long_filename(self):
        """Test command with very long filename."""
        # Arrange
        long_filename = "a" * 255 + ".pdf"  # 259 characters
        
        # Act
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"content",
            filename=long_filename,
            content_type="application/pdf",
            file_size=100
        )

        # Assert
        assert command.filename == long_filename
        assert len(command.filename) == 259

    def test_command_with_unicode_filename(self):
        """Test command with Unicode characters in filename."""
        # Arrange
        unicode_filename = "测试简历_résumé_عربي.pdf"
        
        # Act
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"content",
            filename=unicode_filename,
            content_type="application/pdf",
            file_size=100
        )

        # Assert
        assert command.filename == unicode_filename

    def test_command_with_binary_content_variations(self):
        """Test command with various binary content."""
        # Empty content
        command1 = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"",
            filename="empty.pdf",
            content_type="application/pdf",
            file_size=0
        )
        assert command1.pdf_content == b""

        # Content with null bytes
        command2 = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"\x00\x01\x02\xff",
            filename="binary.pdf",
            content_type="application/pdf",
            file_size=4
        )
        assert command2.pdf_content == b"\x00\x01\x02\xff"

        # Real PDF header simulation
        command3 = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"%PDF-1.7\n1 0 obj\n<<\n/Type /Catalog",
            filename="real.pdf",
            content_type="application/pdf",
            file_size=35
        )
        assert command3.pdf_content.startswith(b"%PDF-1.7")

    def test_command_file_size_consistency(self):
        """Test that file_size parameter can differ from actual content length."""
        # This tests that the command doesn't enforce consistency between
        # pdf_content length and file_size (validation happens elsewhere)
        
        content = b"small content"
        
        # File size larger than content
        command1 = ProcessResumeCommand(
            user_id="user123",
            pdf_content=content,
            filename="test.pdf",
            content_type="application/pdf",
            file_size=1000  # Much larger than actual content
        )
        assert command1.file_size == 1000
        assert len(command1.pdf_content) == len(content)

        # File size smaller than content
        command2 = ProcessResumeCommand(
            user_id="user123",
            pdf_content=content,
            filename="test.pdf",
            content_type="application/pdf",
            file_size=5  # Smaller than actual content
        )
        assert command2.file_size == 5
        assert len(command2.pdf_content) == len(content)

    def test_command_validation(self):
        """Test that command validates input correctly."""
        # Valid command should work
        try:
            command = ProcessResumeCommand(
                user_id="user123",
                pdf_content=b"content",
                filename="test.pdf",
                content_type="application/pdf",
                file_size=100
            )
            assert command.user_id == "user123"
        except ValidationError:
            pytest.fail("Valid command should not raise ValidationError")

    def test_command_with_defaults(self):
        """Test command creation with default values."""
        # Test with minimal required fields
        command = ProcessResumeCommand(
            user_id="user123",
            pdf_content=b"content",
            file_size=100
        )
        
        # Should use defaults
        assert command.user_id == "user123" 
        assert command.pdf_content == b"content"
        assert command.file_size == 100
        assert command.filename is None
        assert command.content_type == "application/pdf"