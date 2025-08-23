"""
Unit tests for Template Command Handler
"""
import pytest
from unittest.mock import AsyncMock, Mock
from datetime import datetime

from backend.src.domains.template.application.handlers.template_command_handler import TemplateCommandHandler
from backend.src.domains.template.application.commands.create_template_command import CreateTemplateCommand
from backend.src.domains.template.application.commands.update_template_command import (
    UpdateTemplateCommand,
    IncrementTemplateUsageCommand,
    DeactivateTemplateCommand,
    ActivateTemplateCommand
)
from backend.src.domains.template.application.dtos.template_dto import TemplateDto
from backend.src.domains.template.domain.template_aggregate import (
    ResumeTemplate,
    Block,
    BlockStyles,
    GlobalStyles
)


class TestTemplateCommandHandler:
    """Test cases for Template Command Handler"""

    def setup_method(self):
        """Set up test fixtures"""
        self.mock_repository = AsyncMock()
        self.handler = TemplateCommandHandler(self.mock_repository)

        # Sample data
        self.sample_block_data = {
            'id': 'block-1',
            'type': 'text',
            'content': 'Sample content',
            'styles': {
                'fontSize': '16px',
                'fontWeight': 'bold',
                'color': '#333333'
            },
            'metadata': {'section': 'header'}
        }

        self.sample_global_styles = {
            'fontFamily': 'Arial, sans-serif',
            'primaryColor': '#333333',
            'secondaryColor': '#666666',
            'backgroundColor': '#ffffff',
            'textColor': '#000000',
            'headingColor': '#222222',
            'pageMargins': '20px',
            'sectionSpacing': '15px'
        }

        def camel_to_snake(camel_str: str) -> str:
            import re
            return re.sub('([a-z0-9])([A-Z])', r'\1_\2', camel_str).lower()
        
        self.sample_template = ResumeTemplate(
            id='template-1',
            name='Test Template',
            description='A test template',
            category='tech',
            blocks=[Block(
                id='block-1',
                type='text',
                content='Sample content',
                styles=BlockStyles(font_size='16px'),
                metadata={'section': 'header'}
            )],
            global_styles=GlobalStyles(**{
                camel_to_snake(key): value 
                for key, value in self.sample_global_styles.items()
            }),
            created_at=datetime(2023, 1, 1),
            updated_at=datetime(2023, 1, 1)
        )

    @pytest.mark.asyncio
    async def test_handle_create_template_success(self):
        """Test successful template creation"""
        command = CreateTemplateCommand(
            name='New Template',
            description='A new template description',
            category='creative',
            blocks=[self.sample_block_data],
            global_styles=self.sample_global_styles,
            is_public=True,
            preview_image_url='/preview.jpg'
        )

        # Mock repository save
        self.mock_repository.save = AsyncMock()

        # Execute command
        result = await self.handler.handle_create_template(command)

        # Verify result
        assert isinstance(result, TemplateDto)
        assert result.name == 'New Template'
        assert result.description == 'A new template description'
        assert result.category == 'creative'
        assert result.is_public is True
        assert result.preview_image_url == '/preview.jpg'
        assert len(result.blocks) == 1
        assert result.blocks[0]['id'] == 'block-1'

        # Verify repository was called
        self.mock_repository.save.assert_called_once()
        saved_template = self.mock_repository.save.call_args[0][0]
        assert isinstance(saved_template, ResumeTemplate)
        assert saved_template.name == 'New Template'

    @pytest.mark.asyncio
    async def test_handle_create_template_with_minimal_data(self):
        """Test template creation with minimal required data"""
        command = CreateTemplateCommand(
            name='Minimal Template',
            description='Minimal description',
            category='business',
            blocks=[self.sample_block_data],
            global_styles=self.sample_global_styles
        )

        self.mock_repository.save = AsyncMock()

        result = await self.handler.handle_create_template(command)

        assert result.name == 'Minimal Template'
        assert result.category == 'business'
        assert result.is_public is True  # Default value
        assert result.preview_image_url is None

    @pytest.mark.asyncio
    async def test_handle_create_template_with_complex_blocks(self):
        """Test template creation with complex block structure"""
        complex_block = {
            'id': 'column-1',
            'type': 'column',
            'content': [self.sample_block_data],
            'styles': {'padding': '20px'},
            'metadata': {'layout': 'two-column'}
        }

        command = CreateTemplateCommand(
            name='Complex Template',
            description='Template with complex blocks',
            category='tech',
            blocks=[complex_block],
            global_styles=self.sample_global_styles
        )

        self.mock_repository.save = AsyncMock()

        result = await self.handler.handle_create_template(command)

        assert len(result.blocks) == 1
        assert result.blocks[0]['type'] == 'column'
        assert result.blocks[0]['id'] == 'column-1'

    @pytest.mark.asyncio
    async def test_handle_update_template_success(self):
        """Test successful template update"""
        self.mock_repository.get_by_id = AsyncMock(return_value=self.sample_template)
        self.mock_repository.save = AsyncMock()

        command = UpdateTemplateCommand(
            template_id='template-1',
            name='Updated Template',
            description='Updated description',
            blocks=[self.sample_block_data],
            preview_image_url='/new-preview.jpg'
        )

        result = await self.handler.handle_update_template(command)

        assert result.name == 'Updated Template'
        assert result.description == 'Updated description'
        assert result.preview_image_url == '/new-preview.jpg'

        # Verify repository calls
        self.mock_repository.get_by_id.assert_called_once_with('template-1')
        self.mock_repository.save.assert_called_once()

    @pytest.mark.asyncio
    async def test_handle_update_template_partial_update(self):
        """Test template update with only some fields"""
        self.mock_repository.get_by_id = AsyncMock(return_value=self.sample_template)
        self.mock_repository.save = AsyncMock()

        command = UpdateTemplateCommand(
            template_id='template-1',
            name='Partially Updated Template'
            # Only updating name, leaving other fields unchanged
        )

        result = await self.handler.handle_update_template(command)

        assert result.name == 'Partially Updated Template'
        # Other fields should remain unchanged from the original template

    @pytest.mark.asyncio
    async def test_handle_update_template_not_found(self):
        """Test template update when template doesn't exist"""
        self.mock_repository.get_by_id = AsyncMock(return_value=None)

        command = UpdateTemplateCommand(
            template_id='nonexistent-template',
            name='Updated Template'
        )

        with pytest.raises(ValueError, match="Template not found: nonexistent-template"):
            await self.handler.handle_update_template(command)

        # Verify save was not called
        self.mock_repository.save.assert_not_called()

    @pytest.mark.asyncio
    async def test_handle_increment_template_usage_success(self):
        """Test successful template usage increment"""
        self.mock_repository.get_by_id = AsyncMock(return_value=self.sample_template)
        self.mock_repository.save = AsyncMock()

        command = IncrementTemplateUsageCommand(template_id='template-1')

        original_usage = self.sample_template.usage_count
        result = await self.handler.handle_increment_template_usage(command)

        assert result.usage_count == original_usage + 1

        # Verify repository calls
        self.mock_repository.get_by_id.assert_called_once_with('template-1')
        self.mock_repository.save.assert_called_once()

    @pytest.mark.asyncio
    async def test_handle_increment_template_usage_not_found(self):
        """Test template usage increment when template doesn't exist"""
        self.mock_repository.get_by_id = AsyncMock(return_value=None)

        command = IncrementTemplateUsageCommand(template_id='nonexistent-template')

        with pytest.raises(ValueError, match="Template not found: nonexistent-template"):
            await self.handler.handle_increment_template_usage(command)

    @pytest.mark.asyncio
    async def test_handle_deactivate_template_success(self):
        """Test successful template deactivation"""
        # Create active template
        active_template = ResumeTemplate(
            id='template-1',
            name='Active Template',
            description='An active template',
            category='tech',
            blocks=[Block(
                id='block-1',
                type='text',
                content='Content',
                styles=BlockStyles()
            )],
            global_styles=GlobalStyles(**{
                key.replace('Color', '_color').replace('Family', '_family').replace('Margins', '_margins').replace('Spacing', '_spacing'): value 
                for key, value in self.sample_global_styles.items()
            }),
            is_active=True
        )

        self.mock_repository.get_by_id = AsyncMock(return_value=active_template)
        self.mock_repository.save = AsyncMock()

        command = DeactivateTemplateCommand(template_id='template-1')

        result = await self.handler.handle_deactivate_template(command)

        assert result.is_active is False

        # Verify repository calls
        self.mock_repository.get_by_id.assert_called_once_with('template-1')
        self.mock_repository.save.assert_called_once()

    @pytest.mark.asyncio
    async def test_handle_activate_template_success(self):
        """Test successful template activation"""
        # Create inactive template
        inactive_template = ResumeTemplate(
            id='template-1',
            name='Inactive Template',
            description='An inactive template',
            category='tech',
            blocks=[Block(
                id='block-1',
                type='text',
                content='Content',
                styles=BlockStyles()
            )],
            global_styles=GlobalStyles(**{
                key.replace('Color', '_color').replace('Family', '_family').replace('Margins', '_margins').replace('Spacing', '_spacing'): value 
                for key, value in self.sample_global_styles.items()
            }),
            is_active=False
        )

        self.mock_repository.get_by_id = AsyncMock(return_value=inactive_template)
        self.mock_repository.save = AsyncMock()

        command = ActivateTemplateCommand(template_id='template-1')

        result = await self.handler.handle_activate_template(command)

        assert result.is_active is True

        # Verify repository calls
        self.mock_repository.get_by_id.assert_called_once_with('template-1')
        self.mock_repository.save.assert_called_once()

    @pytest.mark.asyncio
    async def test_handle_deactivate_template_not_found(self):
        """Test template deactivation when template doesn't exist"""
        self.mock_repository.get_by_id = AsyncMock(return_value=None)

        command = DeactivateTemplateCommand(template_id='nonexistent-template')

        with pytest.raises(ValueError, match="Template not found: nonexistent-template"):
            await self.handler.handle_deactivate_template(command)

    @pytest.mark.asyncio
    async def test_handle_activate_template_not_found(self):
        """Test template activation when template doesn't exist"""
        self.mock_repository.get_by_id = AsyncMock(return_value=None)

        command = ActivateTemplateCommand(template_id='nonexistent-template')

        with pytest.raises(ValueError, match="Template not found: nonexistent-template"):
            await self.handler.handle_activate_template(command)

    def test_template_to_dto_conversion(self):
        """Test template to DTO conversion"""
        result = self.handler._template_to_dto(self.sample_template)

        assert isinstance(result, TemplateDto)
        assert result.id == self.sample_template.id
        assert result.name == self.sample_template.name
        assert result.description == self.sample_template.description
        assert result.category == self.sample_template.category
        assert result.is_public == self.sample_template.is_public
        assert result.is_active == self.sample_template.is_active
        assert result.usage_count == self.sample_template.usage_count
        assert result.created_at == self.sample_template.created_at
        assert result.updated_at == self.sample_template.updated_at

        # Verify blocks and global styles are converted to dict
        assert isinstance(result.blocks, list)
        assert isinstance(result.global_styles, dict)
        assert len(result.blocks) == 1
        assert result.blocks[0]['id'] == 'block-1'

    @pytest.mark.asyncio
    async def test_create_template_with_invalid_block_type(self):
        """Test template creation with invalid block type"""
        invalid_block = {
            'id': 'invalid-block',
            'type': 'invalid-type',
            'content': 'Content',
            'styles': {}
        }

        command = CreateTemplateCommand(
            name='Invalid Template',
            description='Template with invalid block',
            category='tech',
            blocks=[invalid_block],
            global_styles=self.sample_global_styles
        )

        self.mock_repository.save = AsyncMock()

        with pytest.raises(ValueError, match="Invalid block type: invalid-type"):
            await self.handler.handle_create_template(command)

    @pytest.mark.asyncio
    async def test_create_template_repository_error(self):
        """Test template creation when repository save fails"""
        command = CreateTemplateCommand(
            name='New Template',
            description='A new template',
            category='tech',
            blocks=[self.sample_block_data],
            global_styles=self.sample_global_styles
        )

        # Mock repository to raise an error
        self.mock_repository.save = AsyncMock(side_effect=Exception("Database error"))

        with pytest.raises(Exception, match="Database error"):
            await self.handler.handle_create_template(command)