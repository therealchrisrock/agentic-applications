"""
Unit tests for Template Query Handler
"""
import pytest
from unittest.mock import AsyncMock
from datetime import datetime

from backend.src.domains.template.application.handlers.template_query_handler import TemplateQueryHandler
from backend.src.domains.template.application.queries.get_templates_query import (
    GetTemplatesQuery,
    GetTemplateByIdQuery,
    GetPopularTemplatesQuery,
    GetTemplatesByCategoryQuery
)
from backend.src.domains.template.application.dtos.template_dto import TemplateDto, TemplatePreviewDto
from backend.src.domains.template.domain.template_aggregate import (
    ResumeTemplate,
    Block,
    BlockStyles,
    GlobalStyles
)


class TestTemplateQueryHandler:
    """Test cases for Template Query Handler"""

    def setup_method(self):
        """Set up test fixtures"""
        self.mock_repository = AsyncMock()
        self.handler = TemplateQueryHandler(self.mock_repository)

        # Create sample templates
        self.global_styles = GlobalStyles(
            font_family='Arial, sans-serif',
            primary_color='#333333',
            secondary_color='#666666',
            background_color='#ffffff',
            text_color='#000000',
            heading_color='#222222',
            page_margins='20px',
            section_spacing='15px'
        )

        self.sample_block = Block(
            id='block-1',
            type='text',
            content='Sample content',
            styles=BlockStyles(font_size='16px'),
            metadata={'section': 'header'}
        )

        self.template1 = ResumeTemplate(
            id='template-1',
            name='Tech Template',
            description='A template for tech professionals',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_public=True,
            is_active=True,
            usage_count=10,
            created_at=datetime(2023, 1, 1),
            updated_at=datetime(2023, 1, 1)
        )

        self.template2 = ResumeTemplate(
            id='template-2',
            name='Creative Template',
            description='A template for creative professionals',
            category='creative',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_public=True,
            is_active=True,
            usage_count=25,
            created_at=datetime(2023, 1, 2),
            updated_at=datetime(2023, 1, 2)
        )

        self.template3 = ResumeTemplate(
            id='template-3',
            name='Business Template',
            description='A template for business professionals',
            category='business',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_public=False,  # Private template
            is_active=True,
            usage_count=5,
            created_at=datetime(2023, 1, 3),
            updated_at=datetime(2023, 1, 3)
        )

    @pytest.mark.asyncio
    async def test_handle_get_templates_success(self):
        """Test successful template retrieval"""
        # Setup mock
        self.mock_repository.search_templates = AsyncMock(return_value=[self.template1, self.template2])

        query = GetTemplatesQuery(
            category='tech',
            search='template',
            is_public=True,
            limit=20,
            offset=0
        )

        # Execute
        result = await self.handler.handle_get_templates(query)

        # Assert
        assert len(result) == 2
        assert all(isinstance(dto, TemplateDto) for dto in result)
        assert result[0].id == 'template-1'
        assert result[0].name == 'Tech Template'
        assert result[1].id == 'template-2'
        assert result[1].name == 'Creative Template'

        # Verify repository call
        self.mock_repository.search_templates.assert_called_once_with(
            query='template',
            category='tech',
            is_public=True,
            limit=20,
            offset=0
        )

    @pytest.mark.asyncio
    async def test_handle_get_templates_empty_result(self):
        """Test template retrieval with no results"""
        self.mock_repository.search_templates = AsyncMock(return_value=[])

        query = GetTemplatesQuery(search='nonexistent')

        result = await self.handler.handle_get_templates(query)

        assert len(result) == 0
        assert isinstance(result, list)

    @pytest.mark.asyncio
    async def test_handle_get_templates_with_minimal_query(self):
        """Test template retrieval with minimal query parameters"""
        self.mock_repository.search_templates = AsyncMock(return_value=[self.template1])

        query = GetTemplatesQuery()  # Using default values

        result = await self.handler.handle_get_templates(query)

        assert len(result) == 1
        assert result[0].id == 'template-1'

        # Verify repository call with defaults
        self.mock_repository.search_templates.assert_called_once_with(
            query=None,
            category=None,
            is_public=True,
            limit=50,
            offset=0
        )

    @pytest.mark.asyncio
    async def test_handle_get_template_by_id_success(self):
        """Test successful template retrieval by ID"""
        self.mock_repository.get_by_id = AsyncMock(return_value=self.template1)

        query = GetTemplateByIdQuery(template_id='template-1')

        result = await self.handler.handle_get_template_by_id(query)

        assert result is not None
        assert isinstance(result, TemplateDto)
        assert result.id == 'template-1'
        assert result.name == 'Tech Template'
        assert result.category == 'tech'

        # Verify repository call
        self.mock_repository.get_by_id.assert_called_once_with('template-1')

    @pytest.mark.asyncio
    async def test_handle_get_template_by_id_not_found(self):
        """Test template retrieval by ID when template doesn't exist"""
        self.mock_repository.get_by_id = AsyncMock(return_value=None)

        query = GetTemplateByIdQuery(template_id='nonexistent-template')

        result = await self.handler.handle_get_template_by_id(query)

        assert result is None

        # Verify repository call
        self.mock_repository.get_by_id.assert_called_once_with('nonexistent-template')

    @pytest.mark.asyncio
    async def test_handle_get_popular_templates_success(self):
        """Test successful popular templates retrieval"""
        # Order by usage count (template2 has higher usage)
        self.mock_repository.get_popular_templates = AsyncMock(
            return_value=[self.template2, self.template1]
        )

        query = GetPopularTemplatesQuery(limit=5)

        result = await self.handler.handle_get_popular_templates(query)

        assert len(result) == 2
        assert result[0].id == 'template-2'  # Should be first (higher usage)
        assert result[0].usage_count == 25
        assert result[1].id == 'template-1'
        assert result[1].usage_count == 10

        # Verify repository call
        self.mock_repository.get_popular_templates.assert_called_once_with(limit=5)

    @pytest.mark.asyncio
    async def test_handle_get_popular_templates_default_limit(self):
        """Test popular templates retrieval with default limit"""
        self.mock_repository.get_popular_templates = AsyncMock(return_value=[self.template2])

        query = GetPopularTemplatesQuery()  # Using default limit

        result = await self.handler.handle_get_popular_templates(query)

        assert len(result) == 1

        # Verify repository call with default limit
        self.mock_repository.get_popular_templates.assert_called_once_with(limit=10)

    @pytest.mark.asyncio
    async def test_handle_get_templates_by_category_success(self):
        """Test successful template retrieval by category"""
        self.mock_repository.get_by_category = AsyncMock(return_value=[self.template1])

        query = GetTemplatesByCategoryQuery(category='tech', limit=20)

        result = await self.handler.handle_get_templates_by_category(query)

        assert len(result) == 1
        assert result[0].id == 'template-1'
        assert result[0].category == 'tech'

        # Verify repository call
        self.mock_repository.get_by_category.assert_called_once_with('tech')

    @pytest.mark.asyncio
    async def test_handle_get_templates_by_category_with_limit(self):
        """Test template retrieval by category with limit applied"""
        # Return more templates than the limit
        many_templates = [self.template1, self.template2, self.template3]
        self.mock_repository.get_by_category = AsyncMock(return_value=many_templates)

        query = GetTemplatesByCategoryQuery(category='tech', limit=2)

        result = await self.handler.handle_get_templates_by_category(query)

        # Should only return 2 templates due to limit
        assert len(result) == 2
        assert result[0].id == 'template-1'
        assert result[1].id == 'template-2'

    @pytest.mark.asyncio
    async def test_handle_get_templates_by_category_empty_result(self):
        """Test template retrieval by category with no results"""
        self.mock_repository.get_by_category = AsyncMock(return_value=[])

        query = GetTemplatesByCategoryQuery(category='nonexistent')

        result = await self.handler.handle_get_templates_by_category(query)

        assert len(result) == 0

    @pytest.mark.asyncio
    async def test_handle_get_template_previews_success(self):
        """Test successful template previews retrieval"""
        self.mock_repository.search_templates = AsyncMock(return_value=[self.template1, self.template2])

        query = GetTemplatesQuery(category='tech')

        result = await self.handler.handle_get_template_previews(query)

        assert len(result) == 2
        assert all(isinstance(dto, TemplatePreviewDto) for dto in result)
        assert result[0].id == 'template-1'
        assert result[0].name == 'Tech Template'
        
        # Preview DTOs should not have blocks and global_styles
        assert not hasattr(result[0], 'blocks')
        assert not hasattr(result[0], 'global_styles')

    def test_template_to_dto_conversion(self):
        """Test template to DTO conversion"""
        result = self.handler._template_to_dto(self.template1)

        assert isinstance(result, TemplateDto)
        assert result.id == self.template1.id
        assert result.name == self.template1.name
        assert result.description == self.template1.description
        assert result.category == self.template1.category
        assert result.is_public == self.template1.is_public
        assert result.is_active == self.template1.is_active
        assert result.usage_count == self.template1.usage_count
        assert result.created_at == self.template1.created_at
        assert result.updated_at == self.template1.updated_at

        # Verify complex fields are converted
        assert isinstance(result.blocks, list)
        assert isinstance(result.global_styles, dict)
        assert len(result.blocks) == 1
        assert result.blocks[0]['id'] == 'block-1'

    def test_template_to_preview_dto_conversion(self):
        """Test template to preview DTO conversion"""
        result = self.handler._template_to_preview_dto(self.template1)

        assert isinstance(result, TemplatePreviewDto)
        assert result.id == self.template1.id
        assert result.name == self.template1.name
        assert result.description == self.template1.description
        assert result.category == self.template1.category
        assert result.is_public == self.template1.is_public
        assert result.is_active == self.template1.is_active
        assert result.usage_count == self.template1.usage_count
        assert result.created_at == self.template1.created_at

        # Preview DTO should not have blocks, global_styles, or updated_at
        assert not hasattr(result, 'blocks')
        assert not hasattr(result, 'global_styles')
        assert not hasattr(result, 'updated_at')

    @pytest.mark.asyncio
    async def test_repository_error_handling(self):
        """Test handling of repository errors"""
        self.mock_repository.search_templates = AsyncMock(side_effect=Exception("Database error"))

        query = GetTemplatesQuery()

        with pytest.raises(Exception, match="Database error"):
            await self.handler.handle_get_templates(query)

    @pytest.mark.asyncio
    async def test_handle_get_templates_with_private_filter(self):
        """Test template retrieval with private filter"""
        self.mock_repository.search_templates = AsyncMock(return_value=[self.template3])

        query = GetTemplatesQuery(is_public=False)

        result = await self.handler.handle_get_templates(query)

        assert len(result) == 1
        assert result[0].is_public is False

        # Verify repository call with is_public=False
        self.mock_repository.search_templates.assert_called_once_with(
            query=None,
            category=None,
            is_public=False,
            limit=50,
            offset=0
        )

    @pytest.mark.asyncio
    async def test_handle_get_templates_with_offset(self):
        """Test template retrieval with offset for pagination"""
        self.mock_repository.search_templates = AsyncMock(return_value=[self.template2])

        query = GetTemplatesQuery(limit=10, offset=10)

        result = await self.handler.handle_get_templates(query)

        assert len(result) == 1

        # Verify repository call with offset
        self.mock_repository.search_templates.assert_called_once_with(
            query=None,
            category=None,
            is_public=True,
            limit=10,
            offset=10
        )