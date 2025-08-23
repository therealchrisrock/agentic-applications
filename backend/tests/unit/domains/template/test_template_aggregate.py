"""
Unit tests for Template Aggregate Root
"""
import pytest
from datetime import datetime
from unittest.mock import patch

from backend.src.domains.template.domain.template_aggregate import (
    ResumeTemplate,
    Block,
    BlockStyles,
    GlobalStyles
)
from backend.src.domains.template.domain.events import (
    TemplateCreatedEvent,
    TemplateUpdatedEvent,
    TemplateUsedEvent
)


class TestBlockStyles:
    """Test cases for BlockStyles value object"""

    def test_block_styles_creation_with_all_properties(self):
        """Test creating BlockStyles with all properties"""
        styles = BlockStyles(
            font_size="16px",
            font_weight="bold",
            color="#333333",
            background_color="#ffffff",
            padding="10px",
            margin="5px",
            text_align="center",
            line_height="1.5"
        )
        
        assert styles.font_size == "16px"
        assert styles.font_weight == "bold"
        assert styles.color == "#333333"
        assert styles.text_align == "center"

    def test_block_styles_creation_with_minimal_properties(self):
        """Test creating BlockStyles with minimal properties"""
        styles = BlockStyles(font_size="14px")
        
        assert styles.font_size == "14px"
        assert styles.font_weight is None
        assert styles.color is None

    def test_block_styles_to_dict(self):
        """Test BlockStyles to_dict conversion"""
        styles = BlockStyles(
            font_size="16px",
            font_weight="bold",
            text_align="left"
        )
        
        result = styles.to_dict()
        expected = {
            "fontSize": "16px",
            "fontWeight": "bold",
            "textAlign": "left"
        }
        
        assert result == expected

    def test_block_styles_to_dict_excludes_none_values(self):
        """Test BlockStyles to_dict excludes None values"""
        styles = BlockStyles(font_size="16px", color=None)
        result = styles.to_dict()
        
        assert "fontSize" in result
        assert "color" not in result


class TestBlock:
    """Test cases for Block value object"""

    def test_block_creation_text_type(self):
        """Test creating a text block"""
        styles = BlockStyles(font_size="16px")
        block = Block(
            id="text-1",
            type="text",
            content="Hello, World!",
            styles=styles
        )
        
        assert block.id == "text-1"
        assert block.type == "text"
        assert block.content == "Hello, World!"
        assert block.styles == styles

    def test_block_creation_list_type_with_string_content(self):
        """Test creating a list block with string content"""
        styles = BlockStyles()
        block = Block(
            id="list-1",
            type="list",
            content="Item 1, Item 2, Item 3",
            styles=styles
        )
        
        assert block.type == "list"
        assert block.content == "Item 1, Item 2, Item 3"

    def test_block_creation_list_type_with_array_content(self):
        """Test creating a list block with array content"""
        styles = BlockStyles()
        content = ["Item 1", "Item 2", "Item 3"]
        block = Block(
            id="list-1",
            type="list",
            content=content,
            styles=styles
        )
        
        assert block.type == "list"
        assert block.content == content

    def test_block_creation_column_type(self):
        """Test creating a column block with sub-blocks"""
        styles = BlockStyles()
        sub_block = Block(
            id="sub-1",
            type="text",
            content="Sub content",
            styles=styles
        )
        block = Block(
            id="column-1",
            type="column",
            content=[sub_block],
            styles=styles
        )
        
        assert block.type == "column"
        assert len(block.content) == 1
        assert block.content[0] == sub_block

    def test_block_invalid_type_raises_error(self):
        """Test that invalid block type raises ValueError"""
        styles = BlockStyles()
        
        with pytest.raises(ValueError, match="Invalid block type: invalid"):
            Block(
                id="block-1",
                type="invalid",
                content="content",
                styles=styles
            )

    def test_block_text_type_with_invalid_content_raises_error(self):
        """Test that text block with non-string content raises ValueError"""
        styles = BlockStyles()
        
        with pytest.raises(ValueError, match="Block type 'text' requires string content"):
            Block(
                id="text-1",
                type="text",
                content=["invalid", "content"],
                styles=styles
            )

    def test_block_column_type_with_invalid_content_raises_error(self):
        """Test that column block with non-list content raises ValueError"""
        styles = BlockStyles()
        
        with pytest.raises(ValueError, match="Block type 'column' requires list of blocks as content"):
            Block(
                id="column-1",
                type="column",
                content="invalid content",
                styles=styles
            )

    def test_block_to_dict_text_block(self):
        """Test Block to_dict for text block"""
        styles = BlockStyles(font_size="16px")
        block = Block(
            id="text-1",
            type="text",
            content="Hello",
            styles=styles,
            metadata={"section": "header"}
        )
        
        result = block.to_dict()
        expected = {
            "id": "text-1",
            "type": "text",
            "content": "Hello",
            "styles": {"fontSize": "16px"},
            "metadata": {"section": "header"}
        }
        
        assert result == expected

    def test_block_to_dict_column_block(self):
        """Test Block to_dict for column block with sub-blocks"""
        styles = BlockStyles()
        sub_block = Block(
            id="sub-1",
            type="text",
            content="Sub content",
            styles=styles
        )
        block = Block(
            id="column-1",
            type="column",
            content=[sub_block],
            styles=styles
        )
        
        result = block.to_dict()
        
        assert result["id"] == "column-1"
        assert result["type"] == "column"
        assert len(result["content"]) == 1
        assert result["content"][0]["id"] == "sub-1"


class TestGlobalStyles:
    """Test cases for GlobalStyles value object"""

    def test_global_styles_creation(self):
        """Test creating GlobalStyles"""
        styles = GlobalStyles(
            font_family="Arial, sans-serif",
            primary_color="#333333",
            secondary_color="#666666",
            background_color="#ffffff",
            text_color="#000000",
            heading_color="#222222",
            page_margins="20px",
            section_spacing="15px"
        )
        
        assert styles.font_family == "Arial, sans-serif"
        assert styles.primary_color == "#333333"
        assert styles.page_margins == "20px"

    def test_global_styles_to_dict(self):
        """Test GlobalStyles to_dict conversion"""
        styles = GlobalStyles(
            font_family="Arial, sans-serif",
            primary_color="#333333",
            secondary_color="#666666",
            background_color="#ffffff",
            text_color="#000000",
            heading_color="#222222",
            page_margins="20px",
            section_spacing="15px"
        )
        
        result = styles.to_dict()
        expected = {
            "fontFamily": "Arial, sans-serif",
            "primaryColor": "#333333",
            "secondaryColor": "#666666",
            "backgroundColor": "#ffffff",
            "textColor": "#000000",
            "headingColor": "#222222",
            "pageMargins": "20px",
            "sectionSpacing": "15px"
        }
        
        assert result == expected


class TestResumeTemplate:
    """Test cases for ResumeTemplate aggregate root"""

    def setup_method(self):
        """Set up test fixtures"""
        self.block_styles = BlockStyles(font_size="16px")
        self.sample_block = Block(
            id="block-1",
            type="text",
            content="Sample content",
            styles=self.block_styles
        )
        self.global_styles = GlobalStyles(
            font_family="Arial, sans-serif",
            primary_color="#333333",
            secondary_color="#666666",
            background_color="#ffffff",
            text_color="#000000",
            heading_color="#222222",
            page_margins="20px",
            section_spacing="15px"
        )

    def test_template_creation_with_minimal_data(self):
        """Test creating template with minimal required data"""
        template = ResumeTemplate(
            id="template-1",
            name="Test Template",
            description="A test template",
            category="tech",
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        assert template.id == "template-1"
        assert template.name == "Test Template"
        assert template.description == "A test template"
        assert template.category == "tech"
        assert len(template.blocks) == 1
        assert template.is_public is True
        assert template.is_active is True
        assert template.usage_count == 0

    def test_template_creation_with_full_data(self):
        """Test creating template with all data"""
        created_at = datetime(2023, 1, 1, 12, 0, 0)
        template = ResumeTemplate(
            id="template-1",
            name="Full Template",
            description="A complete test template",
            category="creative",
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_public=False,
            is_active=True,
            preview_image_url="/preview.jpg",
            usage_count=5,
            created_at=created_at
        )
        
        assert template.name == "Full Template"
        assert template.category == "creative"
        assert template.is_public is False
        assert template.usage_count == 5
        assert template.preview_image_url == "/preview.jpg"
        assert template.created_at == created_at

    @patch('backend.src.domains.template.domain.template_aggregate.ResumeTemplate._generate_id')
    def test_template_create_class_method(self, mock_generate_id):
        """Test template creation using create class method"""
        mock_generate_id.return_value = "generated-id"
        
        template = ResumeTemplate.create(
            name="New Template",
            description="A newly created template",
            category="business",
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_public=True,
            preview_image_url="/preview.png"
        )
        
        assert template.id == "generated-id"
        assert template.name == "New Template"
        assert template.category == "business"
        assert template.is_public is True
        assert template.preview_image_url == "/preview.png"
        
        # Check that TemplateCreatedEvent was added
        events = template.get_domain_events()
        assert len(events) == 1
        assert isinstance(events[0], TemplateCreatedEvent)
        assert events[0].aggregate_id == "generated-id"

    def test_template_update(self):
        """Test updating template properties"""
        template = ResumeTemplate(
            id="template-1",
            name="Original Name",
            description="Original description",
            category="tech",
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        new_block = Block(
            id="new-block",
            type="heading",
            content="New heading",
            styles=self.block_styles
        )
        
        template.update_template(
            name="Updated Name",
            description="Updated description",
            blocks=[new_block],
            preview_image_url="/new-preview.jpg"
        )
        
        assert template.name == "Updated Name"
        assert template.description == "Updated description"
        assert len(template.blocks) == 1
        assert template.blocks[0].id == "new-block"
        assert template.preview_image_url == "/new-preview.jpg"
        
        # Check that TemplateUpdatedEvent was added
        events = template.get_domain_events()
        assert len(events) == 1
        assert isinstance(events[0], TemplateUpdatedEvent)
        assert events[0].old_name == "Original Name"
        assert events[0].new_name == "Updated Name"

    def test_template_deactivate(self):
        """Test deactivating a template"""
        template = ResumeTemplate(
            id="template-1",
            name="Active Template",
            description="An active template",
            category="tech",
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_active=True
        )
        
        assert template.is_active is True
        
        template.deactivate()
        
        assert template.is_active is False

    def test_template_activate(self):
        """Test activating a template"""
        template = ResumeTemplate(
            id="template-1",
            name="Inactive Template",
            description="An inactive template",
            category="tech",
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_active=False
        )
        
        assert template.is_active is False
        
        template.activate()
        
        assert template.is_active is True

    def test_template_increment_usage(self):
        """Test incrementing template usage count"""
        template = ResumeTemplate(
            id="template-1",
            name="Test Template",
            description="A test template",
            category="tech",
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            usage_count=5
        )
        
        assert template.usage_count == 5
        
        template.increment_usage()
        
        assert template.usage_count == 6
        
        # Check that TemplateUsedEvent was added
        events = template.get_domain_events()
        assert len(events) == 1
        assert isinstance(events[0], TemplateUsedEvent)
        assert events[0].usage_count == 6

    def test_template_make_private(self):
        """Test making a template private"""
        template = ResumeTemplate(
            id="template-1",
            name="Public Template",
            description="A public template",
            category="tech",
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_public=True
        )
        
        assert template.is_public is True
        
        template.make_private()
        
        assert template.is_public is False

    def test_template_make_public(self):
        """Test making a template public"""
        template = ResumeTemplate(
            id="template-1",
            name="Private Template",
            description="A private template",
            category="tech",
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_public=False
        )
        
        assert template.is_public is False
        
        template.make_public()
        
        assert template.is_public is True

    def test_template_validation_empty_name_raises_error(self):
        """Test that empty name raises ValueError"""
        with pytest.raises(ValueError, match="Template name cannot be empty"):
            ResumeTemplate(
                id="template-1",
                name="",
                description="Valid description",
                category="tech",
                blocks=[self.sample_block],
                global_styles=self.global_styles
            )

    def test_template_validation_long_name_raises_error(self):
        """Test that overly long name raises ValueError"""
        long_name = "A" * 101  # 101 characters
        
        with pytest.raises(ValueError, match="Template name cannot exceed 100 characters"):
            ResumeTemplate(
                id="template-1",
                name=long_name,
                description="Valid description",
                category="tech",
                blocks=[self.sample_block],
                global_styles=self.global_styles
            )

    def test_template_validation_empty_description_raises_error(self):
        """Test that empty description raises ValueError"""
        with pytest.raises(ValueError, match="Template description cannot be empty"):
            ResumeTemplate(
                id="template-1",
                name="Valid Name",
                description="",
                category="tech",
                blocks=[self.sample_block],
                global_styles=self.global_styles
            )

    def test_template_validation_long_description_raises_error(self):
        """Test that overly long description raises ValueError"""
        long_description = "A" * 501  # 501 characters
        
        with pytest.raises(ValueError, match="Template description cannot exceed 500 characters"):
            ResumeTemplate(
                id="template-1",
                name="Valid Name",
                description=long_description,
                category="tech",
                blocks=[self.sample_block],
                global_styles=self.global_styles
            )

    def test_template_validation_invalid_category_raises_error(self):
        """Test that invalid category raises ValueError"""
        with pytest.raises(ValueError, match="Invalid category: invalid"):
            ResumeTemplate(
                id="template-1",
                name="Valid Name",
                description="Valid description",
                category="invalid",
                blocks=[self.sample_block],
                global_styles=self.global_styles
            )

    def test_template_validation_empty_blocks_raises_error(self):
        """Test that empty blocks list raises ValueError"""
        with pytest.raises(ValueError, match="Template must have at least one block"):
            ResumeTemplate(
                id="template-1",
                name="Valid Name",
                description="Valid description",
                category="tech",
                blocks=[],
                global_styles=self.global_styles
            )

    def test_template_validation_too_many_blocks_raises_error(self):
        """Test that too many blocks raises ValueError"""
        many_blocks = [self.sample_block] * 51  # 51 blocks
        
        with pytest.raises(ValueError, match="Template cannot have more than 50 blocks"):
            ResumeTemplate(
                id="template-1",
                name="Valid Name",
                description="Valid description",
                category="tech",
                blocks=many_blocks,
                global_styles=self.global_styles
            )

    def test_template_validation_negative_usage_count(self):
        """Test that negative usage count is set to 0"""
        template = ResumeTemplate(
            id="template-1",
            name="Test Template",
            description="A test template",
            category="tech",
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            usage_count=-5
        )
        
        assert template.usage_count == 0

    def test_template_to_dict(self):
        """Test template to_dict conversion"""
        created_at = datetime(2023, 1, 1, 12, 0, 0)
        updated_at = datetime(2023, 1, 2, 12, 0, 0)
        
        template = ResumeTemplate(
            id="template-1",
            name="Test Template",
            description="A test template",
            category="tech",
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            is_public=True,
            is_active=True,
            preview_image_url="/preview.jpg",
            usage_count=10,
            created_at=created_at,
            updated_at=updated_at
        )
        
        result = template.to_dict()
        
        assert result["id"] == "template-1"
        assert result["name"] == "Test Template"
        assert result["description"] == "A test template"
        assert result["category"] == "tech"
        assert len(result["blocks"]) == 1
        assert result["blocks"][0]["id"] == "block-1"
        assert result["global_styles"]["fontFamily"] == "Arial, sans-serif"
        assert result["is_public"] is True
        assert result["is_active"] is True
        assert result["preview_image_url"] == "/preview.jpg"
        assert result["usage_count"] == 10
        assert result["created_at"] == created_at.isoformat()
        assert result["updated_at"] == updated_at.isoformat()

    def test_template_blocks_property_returns_copy(self):
        """Test that blocks property returns a copy, not the original list"""
        template = ResumeTemplate(
            id="template-1",
            name="Test Template",
            description="A test template",
            category="tech",
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        blocks = template.blocks
        blocks.append(Block(
            id="new-block",
            type="text",
            content="New content",
            styles=self.block_styles
        ))
        
        # Original template should still have only one block
        assert len(template.blocks) == 1