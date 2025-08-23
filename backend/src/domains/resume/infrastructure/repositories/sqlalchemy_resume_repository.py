"""SQLAlchemy implementation of Resume Repository."""
from typing import Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc, asc, func
from sqlalchemy.orm import selectinload

from ...domain.resume_repository import ResumeRepository
from ...domain.resume_aggregate import Resume, ResumeStatus
from src.shared.infrastructure.database_models import GeneratedResume as ResumeModel
from src.shared.infrastructure.schemas import GeneratedResumeCreate, GeneratedResumeUpdate


class SqlAlchemyResumeRepository(ResumeRepository):
    """SQLAlchemy implementation of the Resume repository."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, resume_id: str) -> Optional[Resume]:
        """Get resume by ID."""
        stmt = select(ResumeModel).where(ResumeModel.id == resume_id)
        result = await self._session.execute(stmt)
        resume_model = result.scalar_one_or_none()
        
        if not resume_model:
            return None
            
        return self._model_to_domain(resume_model)

    async def get_by_user_id(
        self, 
        user_id: str, 
        status: Optional[ResumeStatus] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Resume]:
        """Get resumes by user ID with optional filtering."""
        stmt = select(ResumeModel).where(ResumeModel.userId == user_id)
        
        # Filter by status if provided
        if status:
            if status == ResumeStatus.ACTIVE:
                stmt = stmt.where(ResumeModel.isActive == True)
            elif status == ResumeStatus.ARCHIVED:
                stmt = stmt.where(ResumeModel.isActive == False)
        
        # Add pagination
        stmt = stmt.offset(offset).limit(limit).order_by(desc(ResumeModel.updatedAt))
        
        result = await self._session.execute(stmt)
        resume_models = result.scalars().all()
        
        return [self._model_to_domain(model) for model in resume_models]

    async def get_by_template_id(self, template_id: str) -> List[Resume]:
        """Get resumes by template ID."""
        stmt = select(ResumeModel).where(ResumeModel.templateId == template_id)
        stmt = stmt.order_by(desc(ResumeModel.createdAt))
        
        result = await self._session.execute(stmt)
        resume_models = result.scalars().all()
        
        return [self._model_to_domain(model) for model in resume_models]

    async def search(
        self,
        user_id: str,
        query: Optional[str] = None,
        status: Optional[ResumeStatus] = None,
        template_id: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Resume]:
        """Search resumes with filters."""
        stmt = select(ResumeModel).where(ResumeModel.userId == user_id)
        
        # Add text search
        if query:
            stmt = stmt.where(
                or_(
                    ResumeModel.title.ilike(f"%{query}%"),
                    ResumeModel.content.ilike(f"%{query}%"),
                    ResumeModel.resume_metadata.ilike(f"%{query}%")
                )
            )
        
        # Filter by status
        if status:
            if status == ResumeStatus.ACTIVE:
                stmt = stmt.where(ResumeModel.isActive == True)
            elif status == ResumeStatus.ARCHIVED:
                stmt = stmt.where(ResumeModel.isActive == False)
        
        # Filter by template
        if template_id:
            stmt = stmt.where(ResumeModel.templateId == template_id)
        
        # Add pagination and ordering
        stmt = stmt.offset(offset).limit(limit).order_by(desc(ResumeModel.updatedAt))
        
        result = await self._session.execute(stmt)
        resume_models = result.scalars().all()
        
        return [self._model_to_domain(model) for model in resume_models]

    async def count_by_user_id(self, user_id: str, status: Optional[ResumeStatus] = None) -> int:
        """Count resumes for a user."""
        stmt = select(func.count(ResumeModel.id)).where(ResumeModel.userId == user_id)
        
        if status:
            if status == ResumeStatus.ACTIVE:
                stmt = stmt.where(ResumeModel.isActive == True)
            elif status == ResumeStatus.ARCHIVED:
                stmt = stmt.where(ResumeModel.isActive == False)
        
        result = await self._session.execute(stmt)
        return result.scalar()

    async def save(self, resume: Resume) -> None:
        """Save resume to database."""
        existing_stmt = select(ResumeModel).where(ResumeModel.id == resume.id)
        result = await self._session.execute(existing_stmt)
        existing_model = result.scalar_one_or_none()
        
        if existing_model:
            # Update existing
            self._update_model_from_domain(existing_model, resume)
        else:
            # Create new
            new_model = self._domain_to_model(resume)
            self._session.add(new_model)
        
        await self._session.commit()

    async def delete(self, resume_id: str) -> bool:
        """Delete resume by ID."""
        stmt = select(ResumeModel).where(ResumeModel.id == resume_id)
        result = await self._session.execute(stmt)
        resume_model = result.scalar_one_or_none()
        
        if resume_model:
            await self._session.delete(resume_model)
            await self._session.commit()
            return True
        
        return False

    async def exists(self, resume_id: str) -> bool:
        """Check if resume exists."""
        stmt = select(func.count(ResumeModel.id)).where(ResumeModel.id == resume_id)
        result = await self._session.execute(stmt)
        count = result.scalar()
        return count > 0

    def _model_to_domain(self, model: ResumeModel) -> Resume:
        """Convert SQLAlchemy model to domain aggregate."""
        # Parse JSON content
        import json
        
        try:
            structured_data = json.loads(model.content) if model.content else {}
            metadata_dict = json.loads(model.resume_metadata) if model.resume_metadata else {}
        except json.JSONDecodeError:
            structured_data = {}
            metadata_dict = {}
        
        # Determine status
        status = ResumeStatus.ACTIVE if model.isActive else ResumeStatus.ARCHIVED
        
        # Create domain aggregate (we'll need to implement the from_persistence method)
        from ...domain.resume_aggregate import ResumeMetadata, ResumeContent
        
        metadata = ResumeMetadata(
            job_title=metadata_dict.get("job_title"),
            company=metadata_dict.get("company"),
            job_description=metadata_dict.get("job_description"),
            custom_notes=metadata_dict.get("custom_notes"),
            target_industry=metadata_dict.get("target_industry"),
            experience_level=metadata_dict.get("experience_level")
        )
        
        content = ResumeContent(
            structured_data=structured_data,
            rendered_blocks=structured_data.get("rendered_blocks", {}),
            generated_html=structured_data.get("generated_html", ""),
            generated_css=structured_data.get("generated_css", "")
        )
        
        # Create resume using factory method
        resume = Resume.from_persistence(
            id=model.id,
            user_id=model.userId,
            profile_id="",  # This would need to be retrieved from user profile
            template_id=model.templateId,
            title=model.title,
            content=content,
            metadata=metadata,
            status=status,
            is_favorite=False,  # This would need to be added to the model
            view_count=0,  # This would need to be added to the model
            export_records=[],  # This would need to be retrieved separately
            created_at=model.createdAt,
            updated_at=model.updatedAt
        )
        
        return resume

    def _domain_to_model(self, resume: Resume) -> ResumeModel:
        """Convert domain aggregate to SQLAlchemy model."""
        import json
        
        # Serialize content and metadata
        content_dict = {
            "structured_data": resume.content.structured_data,
            "rendered_blocks": resume.content.rendered_blocks,
            "generated_html": resume.content.generated_html,
            "generated_css": resume.content.generated_css
        }
        
        metadata_dict = {
            "job_title": resume.metadata.job_title,
            "company": resume.metadata.company,
            "job_description": resume.metadata.job_description,
            "custom_notes": resume.metadata.custom_notes,
            "target_industry": resume.metadata.target_industry,
            "experience_level": resume.metadata.experience_level
        }
        
        return ResumeModel(
            id=resume.id,
            userId=resume.user_id,
            templateId=resume.template_id,
            title=resume.title,
            content=json.dumps(content_dict),
            resume_metadata=json.dumps(metadata_dict),
            isActive=(resume.status == ResumeStatus.ACTIVE),
            version=1,  # Could be tracked in domain
            lastExportedAt=None,  # Would need to be tracked
            exportCount=len(resume.export_records),
            createdAt=resume.created_at,
            updatedAt=resume.updated_at
        )

    def _update_model_from_domain(self, model: ResumeModel, resume: Resume) -> None:
        """Update SQLAlchemy model from domain aggregate."""
        import json
        
        # Serialize content and metadata
        content_dict = {
            "structured_data": resume.content.structured_data,
            "rendered_blocks": resume.content.rendered_blocks,
            "generated_html": resume.content.generated_html,
            "generated_css": resume.content.generated_css
        }
        
        metadata_dict = {
            "job_title": resume.metadata.job_title,
            "company": resume.metadata.company,
            "job_description": resume.metadata.job_description,
            "custom_notes": resume.metadata.custom_notes,
            "target_industry": resume.metadata.target_industry,
            "experience_level": resume.metadata.experience_level
        }
        
        # Update model fields
        model.title = resume.title
        model.content = json.dumps(content_dict)
        model.resume_metadata = json.dumps(metadata_dict)
        model.isActive = (resume.status == ResumeStatus.ACTIVE)
        model.exportCount = len(resume.export_records)
        model.updatedAt = resume.updated_at