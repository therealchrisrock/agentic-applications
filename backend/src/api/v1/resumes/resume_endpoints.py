"""Resume API endpoints."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.infrastructure.database import get_database_session
from src.shared.infrastructure.schemas import (
    GeneratedResumeResponse,
    GeneratedResumeCreate,
    GeneratedResumeUpdate
)
from src.domains.resume.application.commands.resume_commands import (
    GenerateResumeCommand,
    UpdateResumeCommand,
    DeleteResumeCommand,
    ExportResumeCommand
)
from src.domains.resume.application.queries.resume_queries import (
    GetResumeByIdQuery,
    GetUserResumesQuery,
    SearchResumesQuery
)
from src.domains.resume.application.handlers.resume_command_handler import ResumeCommandHandler
from src.domains.resume.application.handlers.resume_query_handler import ResumeQueryHandler
from src.domains.resume.infrastructure.repositories.sqlalchemy_resume_repository import SqlAlchemyResumeRepository
from src.domains.template.infrastructure.repositories.sqlalchemy_template_repository import SqlAlchemyTemplateRepository
from src.domains.resume.application.services.resume_generation_service import ResumeGenerationService
from src.domains.resume.application.services.resume_export_service import ResumeExportService


router = APIRouter()


def get_resume_dependencies(session: AsyncSession = Depends(get_database_session)):
    """Get resume-related dependencies."""
    resume_repository = SqlAlchemyResumeRepository(session)
    template_repository = SqlAlchemyTemplateRepository(session)
    generation_service = ResumeGenerationService()
    export_service = ResumeExportService()
    
    command_handler = ResumeCommandHandler(
        resume_repository=resume_repository,
        template_repository=template_repository,
        generation_service=generation_service,
        export_service=export_service
    )
    
    query_handler = ResumeQueryHandler(
        resume_repository=resume_repository,
        template_repository=template_repository
    )
    
    return command_handler, query_handler


@router.post("/generate", response_model=dict, status_code=status.HTTP_201_CREATED)
async def generate_resume(
    request: GeneratedResumeCreate,
    handlers = Depends(get_resume_dependencies)
):
    """Generate a new resume from template and profile data."""
    command_handler, _ = handlers
    
    # Convert request to command
    command = GenerateResumeCommand(
        user_id=request.userId,
        profile_id="",  # This would be retrieved from user context
        template_id=request.templateId,
        title=request.title,
        job_title=None,
        company=None,
        job_description=None,
        custom_notes=None,
        target_industry=None,
        experience_level=None,
        customizations=None
    )
    
    result = await command_handler.handle_generate_resume(command)
    
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result.message
        )
    
    return {
        "resume_id": result.resume_id,
        "message": result.message,
        "success": result.success,
        "preview_data": result.preview_data.model_dump() if result.preview_data else None
    }


@router.get("/{resume_id}", response_model=GeneratedResumeResponse)
async def get_resume(
    resume_id: str,
    user_id: str = Query(..., description="User ID for authorization"),
    handlers = Depends(get_resume_dependencies)
):
    """Get a specific resume by ID."""
    _, query_handler = handlers
    
    query = GetResumeByIdQuery(resume_id=resume_id, user_id=user_id)
    resume = await query_handler.handle_get_resume(query)
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    # Convert domain model to response schema
    return GeneratedResumeResponse(
        id=resume.id,
        userId=resume.user_id,
        templateId=resume.template_id,
        title=resume.title,
        content=str(resume.content.structured_data),  # JSON string
        metadata=str(resume.metadata.to_dict()),  # JSON string
        isActive=(resume.status.value == "active"),
        version=1,  # This would need to be tracked
        lastExportedAt=None,  # This would need to be tracked
        exportCount=len(resume.export_records),
        createdAt=resume.created_at,
        updatedAt=resume.updated_at
    )


@router.get("/", response_model=List[GeneratedResumeResponse])
async def get_user_resumes(
    user_id: str = Query(..., description="User ID"),
    status_filter: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    handlers = Depends(get_resume_dependencies)
):
    """Get all resumes for a user."""
    _, query_handler = handlers
    
    from src.domains.resume.domain.resume_aggregate import ResumeStatus
    status_enum = None
    if status_filter:
        try:
            status_enum = ResumeStatus(status_filter.lower())
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status filter: {status_filter}"
            )
    
    if status_enum:
        # Use specific status query if filter provided
        from src.domains.resume.application.queries.resume_queries import GetResumesByStatusQuery
        query = GetResumesByStatusQuery(
            user_id=user_id,
            status=status_enum.value if status_enum else None,
            limit=limit,
            offset=offset
        )
    else:
        query = GetUserResumesQuery(
            user_id=user_id,
            limit=limit,
            offset=offset
        )
    
    resumes = await query_handler.handle_get_user_resumes(query)
    
    # Convert to response schemas
    return [
        GeneratedResumeResponse(
            id=resume.id,
            userId=resume.user_id,
            templateId=resume.template_id,
            title=resume.title,
            content=str(resume.content.structured_data),
            metadata=str(resume.metadata.to_dict()),
            isActive=(resume.status.value == "active"),
            version=1,
            lastExportedAt=None,
            exportCount=len(resume.export_records),
            createdAt=resume.created_at,
            updatedAt=resume.updated_at
        )
        for resume in resumes
    ]


@router.put("/{resume_id}", response_model=dict)
async def update_resume(
    resume_id: str,
    request: GeneratedResumeUpdate,
    user_id: str = Query(..., description="User ID for authorization"),
    handlers = Depends(get_resume_dependencies)
):
    """Update an existing resume."""
    command_handler, _ = handlers
    
    import json
    try:
        structured_data = json.loads(request.content) if request.content else {}
    except json.JSONDecodeError:
        structured_data = {}
    
    command = UpdateResumeCommand(
        resume_id=resume_id,
        user_id=user_id,
        structured_data=structured_data,
        rendered_blocks=structured_data.get("rendered_blocks", []),
        generated_html=structured_data.get("generated_html", ""),
        generated_css=structured_data.get("generated_css", "")
    )
    
    success = await command_handler.handle_update_resume(command)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found or access denied"
        )
    
    return {"success": True, "message": "Resume updated successfully"}


@router.delete("/{resume_id}", response_model=dict)
async def delete_resume(
    resume_id: str,
    user_id: str = Query(..., description="User ID for authorization"),
    handlers = Depends(get_resume_dependencies)
):
    """Delete a resume."""
    command_handler, _ = handlers
    
    command = DeleteResumeCommand(resume_id=resume_id, user_id=user_id)
    success = await command_handler.handle_delete_resume(command)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found or access denied"
        )
    
    return {"success": True, "message": "Resume deleted successfully"}


@router.post("/{resume_id}/export", response_model=dict)
async def export_resume(
    resume_id: str,
    export_format: str = Query(..., description="Export format: pdf, docx, html, json"),
    user_id: str = Query(..., description="User ID for authorization"),
    include_private_notes: bool = Query(False),
    custom_filename: Optional[str] = Query(None),
    handlers = Depends(get_resume_dependencies)
):
    """Export a resume in the specified format."""
    command_handler, _ = handlers
    
    command = ExportResumeCommand(
        resume_id=resume_id,
        user_id=user_id,
        format=export_format,
        include_private_notes=include_private_notes,
        custom_filename=custom_filename
    )
    
    result = await command_handler.handle_export_resume(command)
    
    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result.error_message or "Export failed"
        )
    
    return {
        "success": True,
        "message": "Resume exported successfully",
        "download_url": result.download_url,
        "expires_at": result.expires_at.isoformat() if result.expires_at else None
    }


@router.get("/search", response_model=List[GeneratedResumeResponse])
async def search_resumes(
    user_id: str = Query(..., description="User ID"),
    query: str = Query(..., description="Search query"),
    status_filter: Optional[str] = Query(None, description="Filter by status"),
    template_id: Optional[str] = Query(None, description="Filter by template"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    handlers = Depends(get_resume_dependencies)
):
    """Search resumes for a user."""
    _, query_handler = handlers
    
    from src.domains.resume.domain.resume_aggregate import ResumeStatus
    status_enum = None
    if status_filter:
        try:
            status_enum = ResumeStatus(status_filter.lower())
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status filter: {status_filter}"
            )
    
    search_query = SearchResumesQuery(
        user_id=user_id,
        query=query,
        status=status_enum.value if status_enum else None,
        template_id=template_id,
        limit=limit,
        offset=offset
    )
    
    resumes = await query_handler.handle_search_resumes(search_query)
    
    # Convert to response schemas
    return [
        GeneratedResumeResponse(
            id=resume.id,
            userId=resume.user_id,
            templateId=resume.template_id,
            title=resume.title,
            content=str(resume.content.structured_data),
            metadata=str(resume.metadata.to_dict()),
            isActive=(resume.status.value == "active"),
            version=1,
            lastExportedAt=None,
            exportCount=len(resume.export_records),
            createdAt=resume.created_at,
            updatedAt=resume.updated_at
        )
        for resume in resumes
    ]