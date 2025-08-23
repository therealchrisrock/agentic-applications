"""
Integration tests for Template Repository
"""
import pytest
from datetime import datetime

from backend.src.domains.template.domain.template_aggregate import (
    ResumeTemplate,
    Block,
    BlockStyles,
    GlobalStyles
)
from backend.src.domains.template.domain.template_repository import TemplateRepository


class MockTemplateRepository(TemplateRepository):
    """Mock implementation of TemplateRepository for testing"""
    
    def __init__(self):
        self._templates = {}  # In-memory storage
        
    async def save(self, template: ResumeTemplate) -> None:
        """Save a template"""
        self._templates[template.id] = template
        
    async def get_by_id(self, template_id: str) -> ResumeTemplate | None:
        """Get template by ID"""
        return self._templates.get(template_id)
        
    async def get_all_public(self) -> list[ResumeTemplate]:
        """Get all public templates"""
        return [t for t in self._templates.values() if t.is_public and t.is_active]
        
    async def get_by_category(self, category: str) -> list[ResumeTemplate]:
        """Get templates by category"""
        return [
            t for t in self._templates.values() 
            if t.category == category and t.is_public and t.is_active
        ]
        
    async def search_templates(
        self,
        query: str | None = None,
        category: str | None = None,
        is_public: bool = True,
        limit: int = 50,
        offset: int = 0
    ) -> list[ResumeTemplate]:
        """Search templates with filters"""
        templates = list(self._templates.values())
        
        # Apply filters
        if is_public is not None:
            templates = [t for t in templates if t.is_public == is_public]
            
        templates = [t for t in templates if t.is_active]
            
        if category:
            templates = [t for t in templates if t.category == category]
            
        if query:
            templates = [
                t for t in templates 
                if query.lower() in t.name.lower() or query.lower() in t.description.lower()
            ]
            
        # Sort by usage count (desc), then by creation date (desc)
        templates.sort(key=lambda t: (-t.usage_count, -t.created_at.timestamp()))
        
        # Apply pagination
        return templates[offset:offset + limit]
        
    async def get_popular_templates(self, limit: int = 10) -> list[ResumeTemplate]:
        """Get most popular templates by usage count"""
        templates = [t for t in self._templates.values() if t.is_public and t.is_active]
        templates.sort(key=lambda t: -t.usage_count)
        return templates[:limit]
        
    async def delete(self, template_id: str) -> None:
        """Delete a template"""
        if template_id in self._templates:
            del self._templates[template_id]
            
    async def exists(self, template_id: str) -> bool:
        """Check if template exists"""
        return template_id in self._templates
        
    def clear(self):
        """Clear all templates (for testing)"""
        self._templates.clear()


class TestTemplateRepository:
    """Integration tests for Template Repository"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.repository = MockTemplateRepository()
        
        # Common test data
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
            styles=BlockStyles(font_size='16px')
        )
        
    def teardown_method(self):
        """Clean up after each test"""
        self.repository.clear()
        
    @pytest.mark.asyncio
    async def test_save_and_get_template(self):
        """Test saving and retrieving a template"""
        template = ResumeTemplate(
            id='template-1',
            name='Test Template',
            description='A test template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        # Save template
        await self.repository.save(template)
        
        # Retrieve template
        retrieved = await self.repository.get_by_id('template-1')
        
        assert retrieved is not None
        assert retrieved.id == 'template-1'
        assert retrieved.name == 'Test Template'
        assert retrieved.category == 'tech'
        
    @pytest.mark.asyncio
    async def test_get_nonexistent_template(self):
        """Test retrieving a template that doesn't exist"""
        result = await self.repository.get_by_id('nonexistent')
        assert result is None
        
    @pytest.mark.asyncio
    async def test_update_template(self):
        """Test updating an existing template"""
        template = ResumeTemplate(
            id='template-1',
            name='Original Name',
            description='Original description',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        # Save original
        await self.repository.save(template)
        
        # Update template
        template.update_template(name='Updated Name')
        await self.repository.save(template)
        
        # Retrieve updated template
        retrieved = await self.repository.get_by_id('template-1')
        
        assert retrieved.name == 'Updated Name'
        assert retrieved.description == 'Original description'  # Unchanged
        
    @pytest.mark.asyncio
    async def test_get_all_public_templates(self):
        """Test retrieving all public templates"""
        # Create public and private templates
        public_template = ResumeTemplate(
            id='public-1',
            name='Public Template',
            description='A public template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_public=True
        )
        
        private_template = ResumeTemplate(
            id='private-1',
            name='Private Template',
            description='A private template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_public=False
        )
        
        await self.repository.save(public_template)
        await self.repository.save(private_template)
        
        # Get public templates
        public_templates = await self.repository.get_all_public()
        
        assert len(public_templates) == 1
        assert public_templates[0].id == 'public-1'
        assert public_templates[0].is_public is True
        
    @pytest.mark.asyncio
    async def test_get_all_public_excludes_inactive(self):
        """Test that get_all_public excludes inactive templates"""
        active_template = ResumeTemplate(
            id='active-1',
            name='Active Template',
            description='An active template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_public=True,
            is_active=True
        )
        
        inactive_template = ResumeTemplate(
            id='inactive-1',
            name='Inactive Template',
            description='An inactive template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_public=True,
            is_active=False
        )
        
        await self.repository.save(active_template)
        await self.repository.save(inactive_template)
        
        public_templates = await self.repository.get_all_public()
        
        assert len(public_templates) == 1
        assert public_templates[0].id == 'active-1'
        
    @pytest.mark.asyncio
    async def test_get_by_category(self):
        """Test retrieving templates by category"""
        tech_template = ResumeTemplate(
            id='tech-1',
            name='Tech Template',
            description='A tech template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        creative_template = ResumeTemplate(
            id='creative-1',
            name='Creative Template',
            description='A creative template',
            category='creative',
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        await self.repository.save(tech_template)
        await self.repository.save(creative_template)
        
        # Get tech templates
        tech_templates = await self.repository.get_by_category('tech')
        
        assert len(tech_templates) == 1
        assert tech_templates[0].id == 'tech-1'
        assert tech_templates[0].category == 'tech'
        
    @pytest.mark.asyncio
    async def test_search_templates_by_name(self):
        """Test searching templates by name"""
        template1 = ResumeTemplate(
            id='template-1',
            name='Modern Professional',
            description='A modern template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        template2 = ResumeTemplate(
            id='template-2',
            name='Classic Elegant',
            description='An elegant template',
            category='business',
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        await self.repository.save(template1)
        await self.repository.save(template2)
        
        # Search for "modern"
        results = await self.repository.search_templates(query='modern')
        
        assert len(results) == 1
        assert results[0].id == 'template-1'
        
    @pytest.mark.asyncio
    async def test_search_templates_by_description(self):
        """Test searching templates by description"""
        template = ResumeTemplate(
            id='template-1',
            name='Template Name',
            description='This template is perfect for developers',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        await self.repository.save(template)
        
        # Search for "developers"
        results = await self.repository.search_templates(query='developers')
        
        assert len(results) == 1
        assert results[0].id == 'template-1'
        
    @pytest.mark.asyncio
    async def test_search_templates_case_insensitive(self):
        """Test that search is case insensitive"""
        template = ResumeTemplate(
            id='template-1',
            name='MODERN Template',
            description='A template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        await self.repository.save(template)
        
        # Search with lowercase
        results = await self.repository.search_templates(query='modern')
        
        assert len(results) == 1
        assert results[0].id == 'template-1'
        
    @pytest.mark.asyncio
    async def test_search_templates_with_category_filter(self):
        """Test searching templates with category filter"""
        tech_template = ResumeTemplate(
            id='tech-1',
            name='Tech Template',
            description='A tech template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        business_template = ResumeTemplate(
            id='business-1',
            name='Business Template',
            description='A business template',
            category='business',
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        await self.repository.save(tech_template)
        await self.repository.save(business_template)
        
        # Search for templates with 'template' in name, filtered by tech category
        results = await self.repository.search_templates(query='template', category='tech')
        
        assert len(results) == 1
        assert results[0].id == 'tech-1'
        
    @pytest.mark.asyncio
    async def test_search_templates_private_filter(self):
        """Test searching private templates"""
        public_template = ResumeTemplate(
            id='public-1',
            name='Public Template',
            description='A public template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_public=True
        )
        
        private_template = ResumeTemplate(
            id='private-1',
            name='Private Template',
            description='A private template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_public=False
        )
        
        await self.repository.save(public_template)
        await self.repository.save(private_template)
        
        # Search private templates
        private_results = await self.repository.search_templates(is_public=False)
        
        assert len(private_results) == 1
        assert private_results[0].id == 'private-1'
        
    @pytest.mark.asyncio
    async def test_search_templates_pagination(self):
        """Test search templates with pagination"""
        # Create multiple templates
        templates = []
        for i in range(5):
            template = ResumeTemplate(
                id=f'template-{i}',
                name=f'Template {i}',
                description='A template',
                category='tech',
                blocks=[self.sample_block],
                global_styles=self.global_styles,
                created_at=datetime(2023, 1, i + 1)  # Different creation dates
            )
            templates.append(template)
            await self.repository.save(template)
            
        # Get first 2 templates
        first_page = await self.repository.search_templates(limit=2, offset=0)
        
        assert len(first_page) == 2
        
        # Get next 2 templates
        second_page = await self.repository.search_templates(limit=2, offset=2)
        
        assert len(second_page) == 2
        
        # Ensure different templates returned
        first_page_ids = {t.id for t in first_page}
        second_page_ids = {t.id for t in second_page}
        assert first_page_ids.isdisjoint(second_page_ids)
        
    @pytest.mark.asyncio
    async def test_get_popular_templates(self):
        """Test retrieving popular templates sorted by usage"""
        low_usage = ResumeTemplate(
            id='low-usage',
            name='Low Usage Template',
            description='A template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            usage_count=5
        )
        
        high_usage = ResumeTemplate(
            id='high-usage',
            name='High Usage Template',
            description='A template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            usage_count=50
        )
        
        medium_usage = ResumeTemplate(
            id='medium-usage',
            name='Medium Usage Template',
            description='A template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            usage_count=20
        )
        
        await self.repository.save(low_usage)
        await self.repository.save(high_usage)
        await self.repository.save(medium_usage)
        
        # Get popular templates
        popular = await self.repository.get_popular_templates(limit=2)
        
        assert len(popular) == 2
        assert popular[0].id == 'high-usage'  # Highest usage first
        assert popular[1].id == 'medium-usage'  # Second highest
        
    @pytest.mark.asyncio
    async def test_delete_template(self):
        """Test deleting a template"""
        template = ResumeTemplate(
            id='template-1',
            name='Template to Delete',
            description='A template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        # Save template
        await self.repository.save(template)
        assert await self.repository.exists('template-1')
        
        # Delete template
        await self.repository.delete('template-1')
        assert not await self.repository.exists('template-1')
        
        # Verify template is gone
        retrieved = await self.repository.get_by_id('template-1')
        assert retrieved is None
        
    @pytest.mark.asyncio
    async def test_delete_nonexistent_template(self):
        """Test deleting a template that doesn't exist"""
        # Should not raise an error
        await self.repository.delete('nonexistent')
        
    @pytest.mark.asyncio
    async def test_exists_template(self):
        """Test checking if template exists"""
        template = ResumeTemplate(
            id='template-1',
            name='Test Template',
            description='A template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        # Initially doesn't exist
        assert not await self.repository.exists('template-1')
        
        # Save template
        await self.repository.save(template)
        assert await self.repository.exists('template-1')
        
        # Still doesn't exist for other IDs
        assert not await self.repository.exists('other-template')
        
    @pytest.mark.asyncio
    async def test_search_templates_sorting(self):
        """Test that search results are properly sorted"""
        # Create templates with different usage counts and dates
        template1 = ResumeTemplate(
            id='template-1',
            name='Template 1',
            description='A template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            usage_count=10,
            created_at=datetime(2023, 1, 1)
        )
        
        template2 = ResumeTemplate(
            id='template-2',
            name='Template 2',
            description='A template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            usage_count=20,
            created_at=datetime(2023, 1, 2)
        )
        
        template3 = ResumeTemplate(
            id='template-3',
            name='Template 3',
            description='A template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            usage_count=10,  # Same usage as template1
            created_at=datetime(2023, 1, 3)  # But newer date
        )
        
        await self.repository.save(template1)
        await self.repository.save(template2)
        await self.repository.save(template3)
        
        results = await self.repository.search_templates()
        
        # Should be sorted by usage count (desc), then by creation date (desc)
        assert results[0].id == 'template-2'  # Highest usage
        assert results[1].id == 'template-3'  # Same usage as template1, but newer
        assert results[2].id == 'template-1'  # Lowest priority