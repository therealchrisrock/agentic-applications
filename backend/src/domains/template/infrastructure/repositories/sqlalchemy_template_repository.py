"""SQLAlchemy implementation of Template Repository."""
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc, asc, func

from ...domain.template_repository import TemplateRepository
from ...domain.template_aggregate import ResumeTemplate as Template
from src.shared.infrastructure.database_models import ResumeTemplate as TemplateModel


class SqlAlchemyTemplateRepository(TemplateRepository):
    """SQLAlchemy implementation of the Template repository."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, template_id: str) -> Optional[Template]:
        """Get template by ID."""
        stmt = select(TemplateModel).where(TemplateModel.id == template_id)
        result = await self._session.execute(stmt)
        template_model = result.scalar_one_or_none()
        
        if not template_model:
            return None
            
        return self._model_to_domain(template_model)

    async def get_all(
        self, 
        category: Optional[str] = None,
        is_public: bool = True,
        is_active: bool = True,
        limit: int = 50,
        offset: int = 0
    ) -> List[Template]:
        """Get templates with optional filtering."""
        stmt = select(TemplateModel)
        
        # Apply filters
        filters = []
        if category:
            filters.append(TemplateModel.category == category)
        if is_public is not None:
            filters.append(TemplateModel.isPublic == is_public)
        if is_active is not None:
            filters.append(TemplateModel.isActive == is_active)
        
        if filters:
            stmt = stmt.where(and_(*filters))
        
        # Add ordering and pagination
        stmt = stmt.order_by(desc(TemplateModel.usageCount), desc(TemplateModel.createdAt))
        stmt = stmt.offset(offset).limit(limit)
        
        result = await self._session.execute(stmt)
        template_models = result.scalars().all()
        
        return [self._model_to_domain(model) for model in template_models]

    async def get_by_category(self, category: str) -> List[Template]:
        """Get templates by category."""
        stmt = (
            select(TemplateModel)
            .where(
                and_(
                    TemplateModel.category == category,
                    TemplateModel.isPublic == True,
                    TemplateModel.isActive == True
                )
            )
            .order_by(desc(TemplateModel.usageCount))
        )
        
        result = await self._session.execute(stmt)
        template_models = result.scalars().all()
        
        return [self._model_to_domain(model) for model in template_models]

    async def get_all_public(self) -> List[Template]:
        """Get all public templates."""
        stmt = (
            select(TemplateModel)
            .where(
                and_(
                    TemplateModel.isPublic == True,
                    TemplateModel.isActive == True
                )
            )
            .order_by(desc(TemplateModel.usageCount))
        )
        
        result = await self._session.execute(stmt)
        template_models = result.scalars().all()
        
        return [self._model_to_domain(model) for model in template_models]

    async def search_templates(
        self,
        query: Optional[str] = None,
        category: Optional[str] = None,
        is_public: bool = True,
        limit: int = 50,
        offset: int = 0
    ) -> List[Template]:
        """Search templates with filters."""
        stmt = select(TemplateModel)
        
        # Build filters
        filters = []
        if is_public:
            filters.append(TemplateModel.isPublic == True)
            filters.append(TemplateModel.isActive == True)
        
        if query:
            filters.append(
                or_(
                    TemplateModel.name.ilike(f"%{query}%"),
                    TemplateModel.description.ilike(f"%{query}%")
                )
            )
        
        if category:
            filters.append(TemplateModel.category == category)
        
        if filters:
            stmt = stmt.where(and_(*filters))
        
        stmt = stmt.order_by(desc(TemplateModel.usageCount))
        stmt = stmt.offset(offset).limit(limit)
        
        result = await self._session.execute(stmt)
        template_models = result.scalars().all()
        
        return [self._model_to_domain(model) for model in template_models]

    async def get_popular_templates(self, limit: int = 10) -> List[Template]:
        """Get most popular templates by usage count."""
        stmt = (
            select(TemplateModel)
            .where(
                and_(
                    TemplateModel.isPublic == True,
                    TemplateModel.isActive == True
                )
            )
            .order_by(desc(TemplateModel.usageCount))
            .limit(limit)
        )
        
        result = await self._session.execute(stmt)
        template_models = result.scalars().all()
        
        return [self._model_to_domain(model) for model in template_models]

    # Alias methods for backward compatibility
    async def search(
        self,
        query: str,
        category: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Template]:
        """Search templates by name and description (alias for search_templates)."""
        return await self.search_templates(
            query=query,
            category=category,
            is_public=True,
            limit=limit,
            offset=offset
        )

    async def get_popular(self, limit: int = 10) -> List[Template]:
        """Get most popular templates (alias for get_popular_templates)."""
        return await self.get_popular_templates(limit=limit)

    async def save(self, template: Template) -> None:
        """Save template to database."""
        existing_stmt = select(TemplateModel).where(TemplateModel.id == template.id)
        result = await self._session.execute(existing_stmt)
        existing_model = result.scalar_one_or_none()
        
        if existing_model:
            # Update existing
            self._update_model_from_domain(existing_model, template)
        else:
            # Create new
            new_model = self._domain_to_model(template)
            self._session.add(new_model)
        
        await self._session.commit()

    async def delete(self, template_id: str) -> None:
        """Delete template by ID."""
        stmt = select(TemplateModel).where(TemplateModel.id == template_id)
        result = await self._session.execute(stmt)
        template_model = result.scalar_one_or_none()
        
        if template_model:
            await self._session.delete(template_model)
            await self._session.commit()

    async def exists(self, template_id: str) -> bool:
        """Check if template exists."""
        stmt = select(func.count(TemplateModel.id)).where(TemplateModel.id == template_id)
        result = await self._session.execute(stmt)
        count = result.scalar()
        return count > 0

    async def increment_usage_count(self, template_id: str) -> None:
        """Increment usage count for a template."""
        stmt = select(TemplateModel).where(TemplateModel.id == template_id)
        result = await self._session.execute(stmt)
        template_model = result.scalar_one_or_none()
        
        if template_model:
            template_model.usageCount += 1
            await self._session.commit()

    def _model_to_domain(self, model: TemplateModel) -> Template:
        """Convert SQLAlchemy model to domain aggregate."""
        import json
        
        # Parse JSON content
        try:
            blocks_data = json.loads(model.blocks) if model.blocks else []
            global_styles_data = json.loads(model.globalStyles) if model.globalStyles else {}
        except json.JSONDecodeError:
            blocks_data = []
            global_styles_data = {}
        
        # Create domain aggregate using from_persistence method
        from ...domain.template_aggregate import GlobalStyles
        
        global_styles = GlobalStyles(
            font_family=global_styles_data.get("fontFamily"),
            base_font_size=global_styles_data.get("baseFontSize"),
            line_height=global_styles_data.get("lineHeight"),
            color_scheme=global_styles_data.get("colorScheme"),
            page_margins=global_styles_data.get("pageMargins"),
            section_spacing=global_styles_data.get("sectionSpacing")
        )
        
        return Template.from_persistence(
            id=model.id,
            name=model.name,
            description=model.description,
            category=model.category,
            blocks_data=blocks_data,
            global_styles=global_styles,
            is_public=model.isPublic,
            is_active=model.isActive,
            preview_image_url=model.previewImageUrl,
            usage_count=model.usageCount,
            created_at=model.createdAt,
            updated_at=model.updatedAt
        )

    def _domain_to_model(self, template: Template) -> TemplateModel:
        """Convert domain aggregate to SQLAlchemy model."""
        import json
        
        # Serialize blocks and global styles
        blocks_json = json.dumps([block.to_dict() for block in template.blocks])
        global_styles_json = json.dumps(template.global_styles.to_dict())
        
        return TemplateModel(
            id=template.id,
            name=template.name,
            description=template.description,
            category=template.category,
            blocks=blocks_json,
            globalStyles=global_styles_json,
            isPublic=template.is_public,
            isActive=template.is_active,
            previewImageUrl=template.preview_image_url,
            usageCount=template.usage_count,
            createdAt=template.created_at,
            updatedAt=template.updated_at
        )

    def _update_model_from_domain(self, model: TemplateModel, template: Template) -> None:
        """Update SQLAlchemy model from domain aggregate."""
        import json
        
        # Serialize blocks and global styles
        blocks_json = json.dumps([block.to_dict() for block in template.blocks])
        global_styles_json = json.dumps(template.global_styles.to_dict())
        
        # Update model fields
        model.name = template.name
        model.description = template.description
        model.category = template.category
        model.blocks = blocks_json
        model.globalStyles = global_styles_json
        model.isPublic = template.is_public
        model.isActive = template.is_active
        model.previewImageUrl = template.preview_image_url
        model.usageCount = template.usage_count
        model.updatedAt = template.updated_at