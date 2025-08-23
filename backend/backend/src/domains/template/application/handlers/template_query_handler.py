"""
Template Query Handlers
"""
from typing import List, Optional

from backend.src.domains.template.domain.template_repository import TemplateRepository
from backend.src.domains.template.application.queries.get_templates_query import (
    GetTemplatesQuery,
    GetTemplateByIdQuery,
    GetPopularTemplatesQuery,
    GetTemplatesByCategoryQuery
)
from backend.src.domains.template.application.dtos.template_dto import TemplateDto, TemplatePreviewDto


class TemplateQueryHandler:
    """Handler for template-related queries"""

    def __init__(self, template_repository: TemplateRepository):
        self._template_repository = template_repository

    async def handle_get_templates(self, query: GetTemplatesQuery) -> List[TemplateDto]:
        """Handle get templates query"""
        templates = await self._template_repository.search_templates(
            query=query.search,
            category=query.category,
            is_public=query.is_public,
            limit=query.limit,
            offset=query.offset
        )

        return [self._template_to_dto(template) for template in templates]

    async def handle_get_template_by_id(self, query: GetTemplateByIdQuery) -> Optional[TemplateDto]:
        """Handle get template by ID query"""
        template = await self._template_repository.get_by_id(query.template_id)
        
        if not template:
            return None

        return self._template_to_dto(template)

    async def handle_get_popular_templates(self, query: GetPopularTemplatesQuery) -> List[TemplateDto]:
        """Handle get popular templates query"""
        templates = await self._template_repository.get_popular_templates(limit=query.limit)

        return [self._template_to_dto(template) for template in templates]

    async def handle_get_templates_by_category(self, query: GetTemplatesByCategoryQuery) -> List[TemplateDto]:
        """Handle get templates by category query"""
        templates = await self._template_repository.get_by_category(query.category)
        
        # Apply limit
        limited_templates = templates[:query.limit]

        return [self._template_to_dto(template) for template in limited_templates]

    async def handle_get_template_previews(self, query: GetTemplatesQuery) -> List[TemplatePreviewDto]:
        """Handle get template previews query (lightweight version)"""
        templates = await self._template_repository.search_templates(
            query=query.search,
            category=query.category,
            is_public=query.is_public,
            limit=query.limit,
            offset=query.offset
        )

        return [self._template_to_preview_dto(template) for template in templates]

    def _template_to_dto(self, template) -> TemplateDto:
        """Convert template aggregate to full DTO"""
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

    def _template_to_preview_dto(self, template) -> TemplatePreviewDto:
        """Convert template aggregate to preview DTO"""
        return TemplatePreviewDto(
            id=template.id,
            name=template.name,
            description=template.description,
            category=template.category,
            preview_image_url=template.preview_image_url,
            usage_count=template.usage_count,
            is_public=template.is_public,
            is_active=template.is_active,
            created_at=template.created_at
        )