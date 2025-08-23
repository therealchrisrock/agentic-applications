"""
Resume Query Handlers
"""
from typing import List, Optional
from datetime import datetime

from backend.src.domains.resume.domain.resume_repository import ResumeRepository
from backend.src.domains.resume.domain.resume_aggregate import Resume, ResumeStatus
from backend.src.domains.resume.application.queries.resume_queries import (
    GetResumeByIdQuery,
    GetUserResumesQuery,
    GetResumesByStatusQuery,
    GetFavoriteResumesQuery,
    SearchResumesQuery,
    GetRecentResumesQuery,
    GetResumesByTemplateQuery,
    GetResumeStatsQuery,
    GetMostViewedResumesQuery,
    GetResumeExportHistoryQuery,
    GetResumePreviewsQuery
)
from backend.src.domains.resume.application.dtos.resume_dto import (
    ResumeDto,
    ResumePreviewDto,
    ResumeStatsDto,
    ResumeContentDto,
    ResumeMetadataDto,
    ExportRecordDto
)


class ResumeQueryHandler:
    """Handler for resume-related queries"""

    def __init__(self, resume_repository: ResumeRepository):
        self._resume_repository = resume_repository

    async def handle_get_resume_by_id(self, query: GetResumeByIdQuery) -> Optional[ResumeDto]:
        """Handle get resume by ID query"""
        resume = await self._resume_repository.get_by_id(query.resume_id)
        
        if not resume or resume.user_id != query.user_id:
            return None

        # Increment view count
        resume.increment_view_count()
        await self._resume_repository.save(resume)

        return self._resume_to_dto(resume)

    async def handle_get_user_resumes(self, query: GetUserResumesQuery) -> List[ResumeDto]:
        """Handle get user resumes query"""
        resumes = await self._resume_repository.get_by_user_id(
            query.user_id, 
            query.limit, 
            query.offset
        )

        return [self._resume_to_dto(resume) for resume in resumes]

    async def handle_get_resumes_by_status(self, query: GetResumesByStatusQuery) -> List[ResumeDto]:
        """Handle get resumes by status query"""
        try:
            status = ResumeStatus(query.status.lower())
            resumes = await self._resume_repository.get_by_user_and_status(
                query.user_id, 
                status,
                query.limit, 
                query.offset
            )
            return [self._resume_to_dto(resume) for resume in resumes]
        except ValueError:
            return []

    async def handle_get_favorite_resumes(self, query: GetFavoriteResumesQuery) -> List[ResumeDto]:
        """Handle get favorite resumes query"""
        resumes = await self._resume_repository.get_favorites_by_user(query.user_id)
        return [self._resume_to_dto(resume) for resume in resumes]

    async def handle_search_resumes(self, query: SearchResumesQuery) -> List[ResumeDto]:
        """Handle search resumes query"""
        status = None
        if query.status:
            try:
                status = ResumeStatus(query.status.lower())
            except ValueError:
                pass

        resumes = await self._resume_repository.search_resumes(
            user_id=query.user_id,
            query=query.query,
            status=status,
            template_id=query.template_id,
            is_favorite=query.is_favorite,
            created_after=query.created_after,
            created_before=query.created_before,
            limit=query.limit,
            offset=query.offset
        )

        return [self._resume_to_dto(resume) for resume in resumes]

    async def handle_get_recent_resumes(self, query: GetRecentResumesQuery) -> List[ResumeDto]:
        """Handle get recent resumes query"""
        resumes = await self._resume_repository.get_recent_resumes(query.user_id, query.limit)
        return [self._resume_to_dto(resume) for resume in resumes]

    async def handle_get_resumes_by_template(self, query: GetResumesByTemplateQuery) -> List[ResumeDto]:
        """Handle get resumes by template query"""
        resumes = await self._resume_repository.get_by_template_id(query.template_id, query.limit)
        # Don't filter by user here as this might be used for analytics
        return [self._resume_to_dto(resume) for resume in resumes]

    async def handle_get_resume_stats(self, query: GetResumeStatsQuery) -> ResumeStatsDto:
        """Handle get resume stats query"""
        total_count = await self._resume_repository.count_by_user(query.user_id)
        draft_count = await self._resume_repository.count_by_user_and_status(
            query.user_id, ResumeStatus.DRAFT
        )
        completed_count = await self._resume_repository.count_by_user_and_status(
            query.user_id, ResumeStatus.COMPLETED
        )
        archived_count = await self._resume_repository.count_by_user_and_status(
            query.user_id, ResumeStatus.ARCHIVED
        )

        # Get favorites count and total views
        favorites = await self._resume_repository.get_favorites_by_user(query.user_id)
        favorites_count = len(favorites)

        recent_resumes = await self._resume_repository.get_recent_resumes(query.user_id, 1)
        most_recent_update = recent_resumes[0].updated_at if recent_resumes else None

        # Calculate total views across all resumes
        all_resumes = await self._resume_repository.get_by_user_id(query.user_id, limit=1000)
        total_views = sum(resume.view_count for resume in all_resumes)

        return ResumeStatsDto(
            user_id=query.user_id,
            total_resumes=total_count,
            draft_count=draft_count,
            completed_count=completed_count,
            archived_count=archived_count,
            favorites_count=favorites_count,
            total_views=total_views,
            most_recent_update=most_recent_update
        )

    async def handle_get_most_viewed_resumes(self, query: GetMostViewedResumesQuery) -> List[ResumeDto]:
        """Handle get most viewed resumes query"""
        resumes = await self._resume_repository.get_most_viewed(query.user_id, query.limit)
        return [self._resume_to_dto(resume) for resume in resumes]

    async def handle_get_resume_export_history(self, query: GetResumeExportHistoryQuery) -> List[ExportRecordDto]:
        """Handle get resume export history query"""
        resume = await self._resume_repository.get_by_id(query.resume_id)
        
        if not resume or resume.user_id != query.user_id:
            return []

        return [
            ExportRecordDto(
                format=record.format.value,
                exported_at=record.exported_at,
                file_path=record.file_path,
                download_url=record.download_url,
                expires_at=record.expires_at
            )
            for record in resume.export_history
        ]

    async def handle_get_resume_previews(self, query: GetResumePreviewsQuery) -> List[ResumePreviewDto]:
        """Handle get resume previews query (lightweight)"""
        if query.status:
            try:
                status = ResumeStatus(query.status.lower())
                resumes = await self._resume_repository.get_by_user_and_status(
                    query.user_id, status, query.limit, query.offset
                )
            except ValueError:
                return []
        else:
            resumes = await self._resume_repository.get_by_user_id(
                query.user_id, query.limit, query.offset
            )

        return [self._resume_to_preview_dto(resume) for resume in resumes]

    def _resume_to_dto(self, resume: Resume) -> ResumeDto:
        """Convert resume aggregate to full DTO"""
        return ResumeDto(
            id=resume.id,
            user_id=resume.user_id,
            profile_id=resume.profile_id,
            template_id=resume.template_id,
            title=resume.title,
            content=ResumeContentDto(
                structured_data=resume.content.structured_data,
                rendered_blocks=resume.content.rendered_blocks,
                generated_html=resume.content.generated_html,
                generated_css=resume.content.generated_css
            ),
            status=resume.status.value,
            metadata=ResumeMetadataDto(
                job_title=resume.metadata.job_title,
                company=resume.metadata.company,
                job_description=resume.metadata.job_description,
                custom_notes=resume.metadata.custom_notes,
                target_industry=resume.metadata.target_industry,
                experience_level=resume.metadata.experience_level
            ),
            export_history=[
                ExportRecordDto(
                    format=record.format.value,
                    exported_at=record.exported_at,
                    file_path=record.file_path,
                    download_url=record.download_url,
                    expires_at=record.expires_at
                )
                for record in resume.export_history
            ],
            is_favorite=resume.is_favorite,
            view_count=resume.view_count,
            created_at=resume.created_at,
            updated_at=resume.updated_at
        )

    def _resume_to_preview_dto(self, resume: Resume) -> ResumePreviewDto:
        """Convert resume aggregate to preview DTO"""
        return ResumePreviewDto(
            id=resume.id,
            user_id=resume.user_id,
            template_id=resume.template_id,
            title=resume.title,
            status=resume.status.value,
            is_favorite=resume.is_favorite,
            view_count=resume.view_count,
            created_at=resume.created_at,
            updated_at=resume.updated_at,
            job_title=resume.metadata.job_title,
            company=resume.metadata.company
        )