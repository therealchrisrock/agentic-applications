"""
Unit tests for Template Domain Events
"""
import pytest
from datetime import datetime

from backend.src.domains.template.domain.events import (
    TemplateCreatedEvent,
    TemplateUpdatedEvent,
    TemplateUsedEvent,
    TemplateDeactivatedEvent
)


class TestTemplateCreatedEvent:
    """Test cases for TemplateCreatedEvent"""

    def test_template_created_event_creation(self):
        """Test creating TemplateCreatedEvent"""
        occurred_at = datetime(2023, 1, 1, 12, 0, 0)
        
        event = TemplateCreatedEvent(
            aggregate_id='template-1',
            name='New Template',
            category='tech',
            is_public=True,
            occurred_at=occurred_at
        )
        
        assert event.aggregate_id == 'template-1'
        assert event.name == 'New Template'
        assert event.category == 'tech'
        assert event.is_public is True
        assert event.occurred_at == occurred_at
        assert event.event_type == 'TemplateCreated'

    def test_template_created_event_with_private_template(self):
        """Test creating TemplateCreatedEvent for private template"""
        event = TemplateCreatedEvent(
            aggregate_id='private-template',
            name='Private Template',
            category='business',
            is_public=False
        )
        
        assert event.aggregate_id == 'private-template'
        assert event.name == 'Private Template'
        assert event.category == 'business'
        assert event.is_public is False
        assert event.event_type == 'TemplateCreated'

    def test_template_created_event_immutability(self):
        """Test that TemplateCreatedEvent is immutable"""
        event = TemplateCreatedEvent(
            aggregate_id='template-1',
            name='Template',
            category='tech',
            is_public=True
        )
        
        # Should not be able to modify attributes
        with pytest.raises(AttributeError):
            event.name = 'Modified Name'
            
        with pytest.raises(AttributeError):
            event.aggregate_id = 'modified-id'

    def test_template_created_event_default_occurred_at(self):
        """Test that occurred_at defaults to current time"""
        import time
        
        before_creation = datetime.utcnow()
        # Small delay to avoid race condition
        time.sleep(0.001)
        
        event = TemplateCreatedEvent(
            aggregate_id='template-1',
            name='Template',
            category='tech',
            is_public=True
        )
        
        time.sleep(0.001)
        after_creation = datetime.utcnow()
        
        # occurred_at should be between before and after creation
        assert before_creation <= event.occurred_at <= after_creation


class TestTemplateUpdatedEvent:
    """Test cases for TemplateUpdatedEvent"""

    def test_template_updated_event_creation(self):
        """Test creating TemplateUpdatedEvent"""
        updated_at = datetime(2023, 1, 2, 12, 0, 0)
        occurred_at = datetime(2023, 1, 2, 12, 0, 1)
        
        event = TemplateUpdatedEvent(
            aggregate_id='template-1',
            old_name='Old Name',
            new_name='New Name',
            updated_at=updated_at,
            occurred_at=occurred_at
        )
        
        assert event.aggregate_id == 'template-1'
        assert event.old_name == 'Old Name'
        assert event.new_name == 'New Name'
        assert event.updated_at == updated_at
        assert event.occurred_at == occurred_at
        assert event.event_type == 'TemplateUpdated'

    def test_template_updated_event_same_name(self):
        """Test TemplateUpdatedEvent when name doesn't change"""
        event = TemplateUpdatedEvent(
            aggregate_id='template-1',
            old_name='Same Name',
            new_name='Same Name',
            updated_at=datetime.utcnow()
        )
        
        assert event.old_name == 'Same Name'
        assert event.new_name == 'Same Name'
        assert event.event_type == 'TemplateUpdated'

    def test_template_updated_event_immutability(self):
        """Test that TemplateUpdatedEvent is immutable"""
        event = TemplateUpdatedEvent(
            aggregate_id='template-1',
            old_name='Old',
            new_name='New',
            updated_at=datetime.utcnow()
        )
        
        with pytest.raises(AttributeError):
            event.old_name = 'Modified Old'
            
        with pytest.raises(AttributeError):
            event.new_name = 'Modified New'


class TestTemplateUsedEvent:
    """Test cases for TemplateUsedEvent"""

    def test_template_used_event_creation(self):
        """Test creating TemplateUsedEvent"""
        occurred_at = datetime(2023, 1, 3, 12, 0, 0)
        
        event = TemplateUsedEvent(
            aggregate_id='template-1',
            usage_count=25,
            occurred_at=occurred_at
        )
        
        assert event.aggregate_id == 'template-1'
        assert event.usage_count == 25
        assert event.occurred_at == occurred_at
        assert event.event_type == 'TemplateUsed'

    def test_template_used_event_first_usage(self):
        """Test TemplateUsedEvent for first usage"""
        event = TemplateUsedEvent(
            aggregate_id='new-template',
            usage_count=1
        )
        
        assert event.usage_count == 1
        assert event.event_type == 'TemplateUsed'

    def test_template_used_event_high_usage(self):
        """Test TemplateUsedEvent with high usage count"""
        event = TemplateUsedEvent(
            aggregate_id='popular-template',
            usage_count=1000
        )
        
        assert event.usage_count == 1000
        assert event.event_type == 'TemplateUsed'

    def test_template_used_event_immutability(self):
        """Test that TemplateUsedEvent is immutable"""
        event = TemplateUsedEvent(
            aggregate_id='template-1',
            usage_count=10
        )
        
        with pytest.raises(AttributeError):
            event.usage_count = 20
            
        with pytest.raises(AttributeError):
            event.aggregate_id = 'modified-id'


class TestTemplateDeactivatedEvent:
    """Test cases for TemplateDeactivatedEvent"""

    def test_template_deactivated_event_creation(self):
        """Test creating TemplateDeactivatedEvent"""
        deactivated_at = datetime(2023, 1, 4, 12, 0, 0)
        occurred_at = datetime(2023, 1, 4, 12, 0, 1)
        
        event = TemplateDeactivatedEvent(
            aggregate_id='template-1',
            deactivated_at=deactivated_at,
            occurred_at=occurred_at
        )
        
        assert event.aggregate_id == 'template-1'
        assert event.deactivated_at == deactivated_at
        assert event.occurred_at == occurred_at
        assert event.event_type == 'TemplateDeactivated'

    def test_template_deactivated_event_immutability(self):
        """Test that TemplateDeactivatedEvent is immutable"""
        event = TemplateDeactivatedEvent(
            aggregate_id='template-1',
            deactivated_at=datetime.utcnow()
        )
        
        with pytest.raises(AttributeError):
            event.deactivated_at = datetime.utcnow()
            
        with pytest.raises(AttributeError):
            event.aggregate_id = 'modified-id'


class TestDomainEventsIntegration:
    """Test integration of domain events with template aggregate"""

    def setup_method(self):
        """Set up test fixtures"""
        from backend.src.domains.template.domain.template_aggregate import (
            ResumeTemplate, Block, BlockStyles, GlobalStyles
        )
        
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

    def test_template_create_fires_created_event(self):
        """Test that creating template fires TemplateCreatedEvent"""
        from unittest.mock import patch
        from backend.src.domains.template.domain.template_aggregate import ResumeTemplate
        
        with patch.object(ResumeTemplate, '_generate_id', return_value='generated-id'):
            template = ResumeTemplate.create(
                name='New Template',
                description='A new template',
                category='creative',
                blocks=[self.sample_block],
                global_styles=self.global_styles,
                is_public=True
            )
            
            events = template.get_domain_events()
            
            assert len(events) == 1
            assert isinstance(events[0], TemplateCreatedEvent)
            assert events[0].aggregate_id == 'generated-id'
            assert events[0].name == 'New Template'
            assert events[0].category == 'creative'
            assert events[0].is_public is True

    def test_template_update_fires_updated_event(self):
        """Test that updating template fires TemplateUpdatedEvent"""
        from backend.src.domains.template.domain.template_aggregate import ResumeTemplate
        
        template = ResumeTemplate(
            id='template-1',
            name='Original Name',
            description='Original description',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        # Clear any events from creation
        template.clear_domain_events()
        
        # Update template
        template.update_template(name='Updated Name')
        
        events = template.get_domain_events()
        
        assert len(events) == 1
        assert isinstance(events[0], TemplateUpdatedEvent)
        assert events[0].aggregate_id == 'template-1'
        assert events[0].old_name == 'Original Name'
        assert events[0].new_name == 'Updated Name'

    def test_template_increment_usage_fires_used_event(self):
        """Test that incrementing usage fires TemplateUsedEvent"""
        from backend.src.domains.template.domain.template_aggregate import ResumeTemplate
        
        template = ResumeTemplate(
            id='template-1',
            name='Template',
            description='A template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles,
            usage_count=10
        )
        
        # Clear any events from creation
        template.clear_domain_events()
        
        # Increment usage
        template.increment_usage()
        
        events = template.get_domain_events()
        
        assert len(events) == 1
        assert isinstance(events[0], TemplateUsedEvent)
        assert events[0].aggregate_id == 'template-1'
        assert events[0].usage_count == 11

    def test_multiple_operations_multiple_events(self):
        """Test that multiple operations create multiple events"""
        from unittest.mock import patch
        from backend.src.domains.template.domain.template_aggregate import ResumeTemplate
        
        with patch.object(ResumeTemplate, '_generate_id', return_value='test-id'):
            template = ResumeTemplate.create(
                name='Template',
                description='A template',
                category='tech',
                blocks=[self.sample_block],
                global_styles=self.global_styles
            )
            
            # Perform multiple operations
            template.update_template(name='Updated Template')
            template.increment_usage()
            
            events = template.get_domain_events()
            
            # Should have 3 events: Created, Updated, Used
            assert len(events) == 3
            assert isinstance(events[0], TemplateCreatedEvent)
            assert isinstance(events[1], TemplateUpdatedEvent)
            assert isinstance(events[2], TemplateUsedEvent)

    def test_clear_domain_events(self):
        """Test clearing domain events"""
        from backend.src.domains.template.domain.template_aggregate import ResumeTemplate
        
        template = ResumeTemplate(
            id='template-1',
            name='Template',
            description='A template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        # Update to create an event
        template.update_template(name='Updated Template')
        
        # Should have events
        assert len(template.get_domain_events()) > 0
        
        # Clear events
        template.clear_domain_events()
        
        # Should be empty
        assert len(template.get_domain_events()) == 0

    def test_get_domain_events_returns_copy(self):
        """Test that get_domain_events returns a copy of events"""
        from backend.src.domains.template.domain.template_aggregate import ResumeTemplate
        
        template = ResumeTemplate(
            id='template-1',
            name='Template',
            description='A template',
            category='tech',
            blocks=[self.sample_block],
            global_styles=self.global_styles
        )
        
        template.update_template(name='Updated Template')
        
        events1 = template.get_domain_events()
        events2 = template.get_domain_events()
        
        # Should be separate list instances
        assert events1 is not events2
        
        # But should contain the same events
        assert len(events1) == len(events2)
        assert events1[0].aggregate_id == events2[0].aggregate_id