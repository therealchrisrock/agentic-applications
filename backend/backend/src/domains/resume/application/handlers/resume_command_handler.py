"""
Resume Command Handlers
"""
from typing import Optional

from backend.src.domains.resume.domain.resume_repository import ResumeRepository
from backend.src.domains.resume.domain.resume_aggregate import (
    Resume, 
    ResumeMetadata, 
    ResumeStatus, 
    ExportFormat
)
from backend.src.domains.template.domain.template_repository import TemplateRepository
# from backend.src.domains.profile.domain.profile_repository import ProfileRepository
from backend.src.domains.resume.application.commands.resume_commands import (
    GenerateResumeCommand,
    UpdateResumeCommand,
    UpdateResumeMetadataCommand,
    UpdateResumeTitleCommand,
    ChangeResumeStatusCommand,
    ToggleResumeFavoriteCommand,
    ExportResumeCommand,
    DeleteResumeCommand,
    CloneResumeCommand,
    ShareResumeCommand,
    RegenerateResumeCommand
)
from backend.src.domains.resume.application.dtos.resume_dto import (
    ResumeGenerationResultDto,
    ResumeExportResultDto,
    ResumePreviewDto
)
from backend.src.domains.resume.application.services.resume_generation_service import ResumeGenerationService
from backend.src.domains.resume.application.services.resume_export_service import ResumeExportService


class ResumeCommandHandler:
    """Handler for resume-related commands"""

    def __init__(
        self,
        resume_repository: ResumeRepository,
        template_repository: TemplateRepository,
        # profile_repository: ProfileRepository,
        generation_service: ResumeGenerationService,
        export_service: ResumeExportService
    ):
        self._resume_repository = resume_repository
        self._template_repository = template_repository
        # self._profile_repository = profile_repository
        self._generation_service = generation_service
        self._export_service = export_service

    async def handle_generate_resume(self, command: GenerateResumeCommand) -> ResumeGenerationResultDto:
        """Handle generate resume command"""
        try:
            # Get template and profile
            template = await self._template_repository.get_by_id(command.template_id)
            if not template:
                return ResumeGenerationResultDto(
                    resume_id="",
                    success=False,
                    message="Template not found",
                    errors=["Template not found"]
                )

            # profile = await self._profile_repository.get_by_id(command.profile_id)
            profile = None  # Mock for now
            if not profile:
                return ResumeGenerationResultDto(
                    resume_id="",
                    success=False,
                    message="Profile not found",
                    errors=["Profile not found"]
                )

            # Generate resume content
            generation_result = await self._generation_service.generate_resume_content(
                template=template,
                profile=profile,
                customizations=command.customizations
            )

            if not generation_result.success:
                return ResumeGenerationResultDto(
                    resume_id="",
                    success=False,
                    message="Failed to generate resume content",
                    errors=generation_result.errors
                )

            # Create metadata
            metadata = ResumeMetadata(
                job_title=command.job_title,
                company=command.company,
                job_description=command.job_description,
                custom_notes=command.custom_notes,
                target_industry=command.target_industry,
                experience_level=command.experience_level
            )

            # Create resume aggregate
            resume = Resume.create(
                user_id=command.user_id,
                profile_id=command.profile_id,
                template_id=command.template_id,
                title=command.title,
                structured_data=generation_result.structured_data,
                rendered_blocks=generation_result.rendered_blocks,
                metadata=metadata,
                generated_html=generation_result.generated_html,
                generated_css=generation_result.generated_css
            )

            # Save resume
            await self._resume_repository.save(resume)

            # Create preview DTO
            preview_dto = ResumePreviewDto(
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

            return ResumeGenerationResultDto(
                resume_id=resume.id,
                success=True,
                message="Resume generated successfully",
                preview_data=preview_dto
            )

        except Exception as e:
            return ResumeGenerationResultDto(
                resume_id="",
                success=False,
                message=f"Failed to generate resume: {str(e)}",
                errors=[str(e)]
            )

    async def handle_update_resume(self, command: UpdateResumeCommand) -> bool:
        """Handle update resume command"""
        resume = await self._resume_repository.get_by_id(command.resume_id)
        if not resume or resume.user_id != command.user_id:
            return False

        resume.update_content(
            structured_data=command.structured_data,
            rendered_blocks=command.rendered_blocks,
            generated_html=command.generated_html,
            generated_css=command.generated_css
        )

        await self._resume_repository.save(resume)
        return True

    async def handle_update_resume_metadata(self, command: UpdateResumeMetadataCommand) -> bool:
        """Handle update resume metadata command"""
        resume = await self._resume_repository.get_by_id(command.resume_id)
        if not resume or resume.user_id != command.user_id:
            return False

        resume.update_metadata(
            job_title=command.job_title,
            company=command.company,
            job_description=command.job_description,
            custom_notes=command.custom_notes,
            target_industry=command.target_industry,
            experience_level=command.experience_level
        )

        await self._resume_repository.save(resume)
        return True

    async def handle_update_resume_title(self, command: UpdateResumeTitleCommand) -> bool:
        """Handle update resume title command"""
        resume = await self._resume_repository.get_by_id(command.resume_id)
        if not resume or resume.user_id != command.user_id:
            return False

        resume.update_title(command.title)
        await self._resume_repository.save(resume)
        return True

    async def handle_change_resume_status(self, command: ChangeResumeStatusCommand) -> bool:
        """Handle change resume status command"""
        resume = await self._resume_repository.get_by_id(command.resume_id)
        if not resume or resume.user_id != command.user_id:
            return False

        if command.status == ResumeStatus.COMPLETED.value:
            resume.mark_as_completed()
        elif command.status == ResumeStatus.ARCHIVED.value:
            resume.archive()
        elif command.status == ResumeStatus.DRAFT.value and resume.status == ResumeStatus.ARCHIVED:
            resume.unarchive()

        await self._resume_repository.save(resume)
        return True

    async def handle_toggle_resume_favorite(self, command: ToggleResumeFavoriteCommand) -> bool:
        """Handle toggle resume favorite command"""
        resume = await self._resume_repository.get_by_id(command.resume_id)
        if not resume or resume.user_id != command.user_id:
            return False

        resume.toggle_favorite()
        await self._resume_repository.save(resume)
        return True

    async def handle_export_resume(self, command: ExportResumeCommand) -> ResumeExportResultDto:
        """Handle export resume command"""
        resume = await self._resume_repository.get_by_id(command.resume_id)
        if not resume or resume.user_id != command.user_id:
            return ResumeExportResultDto(
                resume_id=command.resume_id,
                format=command.format,
                success=False,
                error_message="Resume not found or access denied"
            )

        try:
            export_format = ExportFormat(command.format.lower())
            
            export_result = await self._export_service.export_resume(
                resume=resume,
                format=export_format,
                include_private_notes=command.include_private_notes,
                custom_filename=command.custom_filename
            )

            if export_result.success:
                # Add export record to resume
                resume.add_export_record(
                    format=export_format,
                    file_path=export_result.file_path,
                    download_url=export_result.download_url,
                    expires_at=export_result.expires_at
                )
                await self._resume_repository.save(resume)

            return ResumeExportResultDto(
                resume_id=command.resume_id,
                format=command.format,
                success=export_result.success,
                file_path=export_result.file_path,
                download_url=export_result.download_url,
                expires_at=export_result.expires_at,
                error_message=export_result.error_message
            )

        except ValueError:
            return ResumeExportResultDto(
                resume_id=command.resume_id,
                format=command.format,
                success=False,
                error_message="Invalid export format"
            )
        except Exception as e:
            return ResumeExportResultDto(
                resume_id=command.resume_id,
                format=command.format,
                success=False,
                error_message=str(e)
            )

    async def handle_delete_resume(self, command: DeleteResumeCommand) -> bool:
        """Handle delete resume command"""
        resume = await self._resume_repository.get_by_id(command.resume_id)
        if not resume or resume.user_id != command.user_id:
            return False

        resume.delete()
        await self._resume_repository.delete(command.resume_id)
        return True

    async def handle_clone_resume(self, command: CloneResumeCommand) -> Optional[str]:
        """Handle clone resume command"""
        source_resume = await self._resume_repository.get_by_id(command.source_resume_id)
        if not source_resume or source_resume.user_id != command.user_id:
            return None

        # Create new resume with cloned content
        metadata = source_resume.metadata if command.clone_metadata else ResumeMetadata()
        
        cloned_resume = Resume.create(
            user_id=command.user_id,
            profile_id=source_resume.profile_id,
            template_id=source_resume.template_id,
            title=command.new_title,
            structured_data=source_resume.content.structured_data,
            rendered_blocks=source_resume.content.rendered_blocks,
            metadata=metadata,
            generated_html=source_resume.content.generated_html,
            generated_css=source_resume.content.generated_css
        )

        await self._resume_repository.save(cloned_resume)
        return cloned_resume.id

    async def handle_share_resume(self, command: ShareResumeCommand) -> bool:
        """Handle share resume command"""
        resume = await self._resume_repository.get_by_id(command.resume_id)
        if not resume or resume.user_id != command.user_id:
            return False

        # TODO: Implement sharing logic (email, social media, etc.)
        # For now, just increment view count as sharing implies viewing
        resume.increment_view_count()
        await self._resume_repository.save(resume)
        return True

    async def handle_regenerate_resume(self, command: RegenerateResumeCommand) -> ResumeGenerationResultDto:
        """Handle regenerate resume command"""
        resume = await self._resume_repository.get_by_id(command.resume_id)
        if not resume or resume.user_id != command.user_id:
            return ResumeGenerationResultDto(
                resume_id=command.resume_id,
                success=False,
                message="Resume not found or access denied",
                errors=["Resume not found or access denied"]
            )

        try:
            # Use provided template or existing one
            template_id = command.template_id or resume.template_id
            template = await self._template_repository.get_by_id(template_id)
            if not template:
                return ResumeGenerationResultDto(
                    resume_id=command.resume_id,
                    success=False,
                    message="Template not found",
                    errors=["Template not found"]
                )

            # profile = await self._profile_repository.get_by_id(resume.profile_id)
            profile = None  # Mock for now
            if not profile:
                return ResumeGenerationResultDto(
                    resume_id=command.resume_id,
                    success=False,
                    message="Profile not found",
                    errors=["Profile not found"]
                )

            # Generate new content
            customizations = resume.content.structured_data if command.preserve_customizations else None
            generation_result = await self._generation_service.generate_resume_content(
                template=template,
                profile=profile,
                customizations=customizations
            )

            if not generation_result.success:
                return ResumeGenerationResultDto(
                    resume_id=command.resume_id,
                    success=False,
                    message="Failed to regenerate resume content",
                    errors=generation_result.errors
                )

            # Update resume content
            resume.update_content(
                structured_data=generation_result.structured_data,
                rendered_blocks=generation_result.rendered_blocks,
                generated_html=generation_result.generated_html,
                generated_css=generation_result.generated_css
            )

            await self._resume_repository.save(resume)

            return ResumeGenerationResultDto(
                resume_id=command.resume_id,
                success=True,
                message="Resume regenerated successfully"
            )

        except Exception as e:
            return ResumeGenerationResultDto(
                resume_id=command.resume_id,
                success=False,
                message=f"Failed to regenerate resume: {str(e)}",
                errors=[str(e)]
            )