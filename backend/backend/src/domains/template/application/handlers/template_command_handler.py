"""
Template Command Handlers
"""
from typing import Optional

from backend.src.domains.template.domain.template_aggregate import (
    ResumeTemplate,
    Block,
    BlockStyles,
    GlobalStyles
)
from backend.src.domains.template.domain.template_repository import TemplateRepository
from backend.src.domains.template.application.commands.create_template_command import CreateTemplateCommand
from backend.src.domains.template.application.commands.update_template_command import (
    UpdateTemplateCommand,
    IncrementTemplateUsageCommand,
    DeactivateTemplateCommand,
    ActivateTemplateCommand
)
from backend.src.domains.template.application.dtos.template_dto import TemplateDto


class TemplateCommandHandler:
    """Handler for template-related commands"""

    def __init__(self, template_repository: TemplateRepository):
        self._template_repository = template_repository

    async def handle_create_template(self, command: CreateTemplateCommand) -> TemplateDto:
        """Handle create template command"""
        # Convert JSON blocks to Block objects
        blocks = []
        for block_data in command.blocks:
            # Convert styles
            styles_data = block_data.get('styles', {})
            styles = BlockStyles(
                font_size=styles_data.get('fontSize'),
                font_weight=styles_data.get('fontWeight'),
                color=styles_data.get('color'),
                background_color=styles_data.get('backgroundColor'),
                padding=styles_data.get('padding'),
                margin=styles_data.get('margin'),
                text_align=styles_data.get('textAlign'),
                line_height=styles_data.get('lineHeight')
            )
            
            # Create block
            block = Block(
                id=block_data['id'],
                type=block_data['type'],
                content=block_data['content'],
                styles=styles,
                metadata=block_data.get('metadata')
            )
            blocks.append(block)

        # Convert global styles
        global_styles = GlobalStyles(
            font_family=command.global_styles['fontFamily'],
            primary_color=command.global_styles['primaryColor'],
            secondary_color=command.global_styles['secondaryColor'],
            background_color=command.global_styles['backgroundColor'],
            text_color=command.global_styles['textColor'],
            heading_color=command.global_styles['headingColor'],
            page_margins=command.global_styles['pageMargins'],
            section_spacing=command.global_styles['sectionSpacing']
        )

        # Create template
        template = ResumeTemplate.create(
            name=command.name,
            description=command.description,
            category=command.category,
            blocks=blocks,
            global_styles=global_styles,
            is_public=command.is_public,
            preview_image_url=command.preview_image_url
        )

        # Save template
        await self._template_repository.save(template)

        return self._template_to_dto(template)

    async def handle_update_template(self, command: UpdateTemplateCommand) -> TemplateDto:
        """Handle update template command"""
        template = await self._template_repository.get_by_id(command.template_id)
        
        if not template:
            raise ValueError(f"Template not found: {command.template_id}")

        # Convert blocks if provided
        blocks = None
        if command.blocks is not None:
            blocks = []
            for block_data in command.blocks:
                styles_data = block_data.get('styles', {})
                styles = BlockStyles(
                    font_size=styles_data.get('fontSize'),
                    font_weight=styles_data.get('fontWeight'),
                    color=styles_data.get('color'),
                    background_color=styles_data.get('backgroundColor'),
                    padding=styles_data.get('padding'),
                    margin=styles_data.get('margin'),
                    text_align=styles_data.get('textAlign'),
                    line_height=styles_data.get('lineHeight')
                )
                
                block = Block(
                    id=block_data['id'],
                    type=block_data['type'],
                    content=block_data['content'],
                    styles=styles,
                    metadata=block_data.get('metadata')
                )
                blocks.append(block)

        # Convert global styles if provided
        global_styles = None
        if command.global_styles is not None:
            global_styles = GlobalStyles(
                font_family=command.global_styles['fontFamily'],
                primary_color=command.global_styles['primaryColor'],
                secondary_color=command.global_styles['secondaryColor'],
                background_color=command.global_styles['backgroundColor'],
                text_color=command.global_styles['textColor'],
                heading_color=command.global_styles['headingColor'],
                page_margins=command.global_styles['pageMargins'],
                section_spacing=command.global_styles['sectionSpacing']
            )

        # Update template
        template.update_template(
            name=command.name,
            description=command.description,
            blocks=blocks,
            global_styles=global_styles,
            preview_image_url=command.preview_image_url
        )

        # Save updated template
        await self._template_repository.save(template)

        return self._template_to_dto(template)

    async def handle_increment_template_usage(self, command: IncrementTemplateUsageCommand) -> TemplateDto:
        """Handle increment template usage command"""
        template = await self._template_repository.get_by_id(command.template_id)
        
        if not template:
            raise ValueError(f"Template not found: {command.template_id}")

        template.increment_usage()
        await self._template_repository.save(template)

        return self._template_to_dto(template)

    async def handle_deactivate_template(self, command: DeactivateTemplateCommand) -> TemplateDto:
        """Handle deactivate template command"""
        template = await self._template_repository.get_by_id(command.template_id)
        
        if not template:
            raise ValueError(f"Template not found: {command.template_id}")

        template.deactivate()
        await self._template_repository.save(template)

        return self._template_to_dto(template)

    async def handle_activate_template(self, command: ActivateTemplateCommand) -> TemplateDto:
        """Handle activate template command"""
        template = await self._template_repository.get_by_id(command.template_id)
        
        if not template:
            raise ValueError(f"Template not found: {command.template_id}")

        template.activate()
        await self._template_repository.save(template)

        return self._template_to_dto(template)

    def _template_to_dto(self, template: ResumeTemplate) -> TemplateDto:
        """Convert template aggregate to DTO"""
        return TemplateDto(
            id=template.id,
            name=template.name,
            description=template.description,
            category=template.category,
            blocks=[block.to_dict() for block in template.blocks],
            global_styles=template.global_styles.to_dict(),
            is_public=template.is_public,
            is_active=template.is_active,
            preview_image_url=template.preview_image_url,
            usage_count=template.usage_count,
            created_at=template.created_at,
            updated_at=template.updated_at
        )