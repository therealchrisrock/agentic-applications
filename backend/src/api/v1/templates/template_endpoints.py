"""Template API endpoints."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.infrastructure.database import get_database_session
from src.shared.infrastructure.schemas import (
    ResumeTemplateResponse,
    ResumeTemplateCreate,
    ResumeTemplateUpdate
)
from src.domains.template.infrastructure.repositories.sqlalchemy_template_repository import SqlAlchemyTemplateRepository


router = APIRouter()


def get_template_repository(session: AsyncSession = Depends(get_database_session)):
    """Get template repository dependency."""
    return SqlAlchemyTemplateRepository(session)


@router.get("/categories", response_model=List[str])
async def get_template_categories():
    """Get all available template categories."""
    return ["tech", "business", "creative", "academic"]


@router.get("/", response_model=List[ResumeTemplateResponse])
async def get_templates(
    category: Optional[str] = Query(None, description="Filter by category"),
    is_public: bool = Query(True, description="Filter by public templates"),
    is_active: bool = Query(True, description="Filter by active templates"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    repository: SqlAlchemyTemplateRepository = Depends(get_template_repository)
):
    """Get all templates with optional filtering."""
    templates = await repository.get_all(
        category=category,
        is_public=is_public,
        is_active=is_active,
        limit=limit,
        offset=offset
    )
    
    return [
        ResumeTemplateResponse(
            id=template.id,
            name=template.name,
            description=template.description,
            category=template.category,
            blocks=str(template.blocks),  # JSON string representation
            globalStyles=str(template.global_styles.to_dict()),  # JSON string
            isPublic=template.is_public,
            isActive=template.is_active,
            previewImageUrl=template.preview_image_url,
            usageCount=template.usage_count,
            createdAt=template.created_at,
            updatedAt=template.updated_at
        )
        for template in templates
    ]


@router.get("/popular", response_model=List[ResumeTemplateResponse])
async def get_popular_templates(
    limit: int = Query(10, ge=1, le=50),
    repository: SqlAlchemyTemplateRepository = Depends(get_template_repository)
):
    """Get most popular templates."""
    templates = await repository.get_popular(limit=limit)
    
    return [
        ResumeTemplateResponse(
            id=template.id,
            name=template.name,
            description=template.description,
            category=template.category,
            blocks=str(template.blocks),
            globalStyles=str(template.global_styles.to_dict()),
            isPublic=template.is_public,
            isActive=template.is_active,
            previewImageUrl=template.preview_image_url,
            usageCount=template.usage_count,
            createdAt=template.created_at,
            updatedAt=template.updated_at
        )
        for template in templates
    ]


@router.get("/categories/{category}", response_model=List[ResumeTemplateResponse])
async def get_templates_by_category(
    category: str,
    repository: SqlAlchemyTemplateRepository = Depends(get_template_repository)
):
    """Get templates by category."""
    templates = await repository.get_by_category(category)
    
    return [
        ResumeTemplateResponse(
            id=template.id,
            name=template.name,
            description=template.description,
            category=template.category,
            blocks=str(template.blocks),
            globalStyles=str(template.global_styles.to_dict()),
            isPublic=template.is_public,
            isActive=template.is_active,
            previewImageUrl=template.preview_image_url,
            usageCount=template.usage_count,
            createdAt=template.created_at,
            updatedAt=template.updated_at
        )
        for template in templates
    ]


@router.get("/search", response_model=List[ResumeTemplateResponse])
async def search_templates(
    query: str = Query(..., description="Search query"),
    category: Optional[str] = Query(None, description="Filter by category"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    repository: SqlAlchemyTemplateRepository = Depends(get_template_repository)
):
    """Search templates by name and description."""
    templates = await repository.search(
        query=query,
        category=category,
        limit=limit,
        offset=offset
    )
    
    return [
        ResumeTemplateResponse(
            id=template.id,
            name=template.name,
            description=template.description,
            category=template.category,
            blocks=str(template.blocks),
            globalStyles=str(template.global_styles.to_dict()),
            isPublic=template.is_public,
            isActive=template.is_active,
            previewImageUrl=template.preview_image_url,
            usageCount=template.usage_count,
            createdAt=template.created_at,
            updatedAt=template.updated_at
        )
        for template in templates
    ]


@router.get("/{template_id}", response_model=ResumeTemplateResponse)
async def get_template(
    template_id: str,
    repository: SqlAlchemyTemplateRepository = Depends(get_template_repository)
):
    """Get a specific template by ID."""
    template = await repository.get_by_id(template_id)
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    return ResumeTemplateResponse(
        id=template.id,
        name=template.name,
        description=template.description,
        category=template.category,
        blocks=str(template.blocks),
        globalStyles=str(template.global_styles.to_dict()),
        isPublic=template.is_public,
        isActive=template.is_active,
        previewImageUrl=template.preview_image_url,
        usageCount=template.usage_count,
        createdAt=template.created_at,
        updatedAt=template.updated_at
    )


@router.post("/", response_model=ResumeTemplateResponse, status_code=status.HTTP_201_CREATED)
async def create_template(
    request: ResumeTemplateCreate,
    repository: SqlAlchemyTemplateRepository = Depends(get_template_repository)
):
    """Create a new template."""
    import json
    from src.domains.template.domain.template_aggregate import ResumeTemplate, Block, BlockStyles, GlobalStyles
    
    # Parse blocks from JSON string
    try:
        blocks_data = json.loads(request.blocks)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid blocks JSON"
        )
    
    # Parse global styles from JSON string
    try:
        global_styles_data = json.loads(request.globalStyles)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid global styles JSON"
        )
    
    # Create domain objects
    blocks = []
    for block_data in blocks_data:
        styles = BlockStyles(**block_data.get('styles', {}))
        block = Block(
            id=block_data['id'],
            type=block_data['type'],
            content=block_data['content'],
            styles=styles,
            metadata=block_data.get('metadata')
        )
        blocks.append(block)
    
    global_styles = GlobalStyles(**global_styles_data)
    
    # Create template using domain factory
    template = ResumeTemplate.create(
        name=request.name,
        description=request.description,
        category=request.category,
        blocks=blocks,
        global_styles=global_styles,
        is_public=request.isPublic,
        preview_image_url=request.previewImageUrl
    )
    
    # Save to repository
    await repository.save(template)
    
    return ResumeTemplateResponse(
        id=template.id,
        name=template.name,
        description=template.description,
        category=template.category,
        blocks=request.blocks,  # Return original JSON
        globalStyles=request.globalStyles,  # Return original JSON
        isPublic=template.is_public,
        isActive=template.is_active,
        previewImageUrl=template.preview_image_url,
        usageCount=template.usage_count,
        createdAt=template.created_at,
        updatedAt=template.updated_at
    )


@router.put("/{template_id}", response_model=ResumeTemplateResponse)
async def update_template(
    template_id: str,
    request: ResumeTemplateUpdate,
    repository: SqlAlchemyTemplateRepository = Depends(get_template_repository)
):
    """Update an existing template."""
    template = await repository.get_by_id(template_id)
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    # Parse updated blocks and global styles if provided
    blocks = None
    global_styles = None
    
    if request.blocks:
        import json
        try:
            blocks_data = json.loads(request.blocks)
            from src.domains.template.domain.template_aggregate import Block, BlockStyles
            
            blocks = []
            for block_data in blocks_data:
                styles = BlockStyles(**block_data.get('styles', {}))
                block = Block(
                    id=block_data['id'],
                    type=block_data['type'],
                    content=block_data['content'],
                    styles=styles,
                    metadata=block_data.get('metadata')
                )
                blocks.append(block)
        except (json.JSONDecodeError, KeyError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid blocks JSON"
            )
    
    if request.globalStyles:
        import json
        try:
            global_styles_data = json.loads(request.globalStyles)
            from src.domains.template.domain.template_aggregate import GlobalStyles
            global_styles = GlobalStyles(**global_styles_data)
        except (json.JSONDecodeError, TypeError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid global styles JSON"
            )
    
    # Update template using domain methods
    template.update_template(
        name=request.name,
        description=request.description,
        blocks=blocks,
        global_styles=global_styles,
        preview_image_url=request.previewImageUrl
    )
    
    # Update public/active flags if provided
    if request.isPublic is not None:
        template._is_public = request.isPublic
    if request.isActive is not None:
        template._is_active = request.isActive
    
    # Save to repository
    await repository.save(template)
    
    return ResumeTemplateResponse(
        id=template.id,
        name=template.name,
        description=template.description,
        category=template.category,
        blocks=str(template.blocks),
        globalStyles=str(template.global_styles.to_dict()),
        isPublic=template.is_public,
        isActive=template.is_active,
        previewImageUrl=template.preview_image_url,
        usageCount=template.usage_count,
        createdAt=template.created_at,
        updatedAt=template.updated_at
    )


@router.delete("/{template_id}", response_model=dict)
async def delete_template(
    template_id: str,
    repository: SqlAlchemyTemplateRepository = Depends(get_template_repository)
):
    """Delete a template."""
    success = await repository.delete(template_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    return {"success": True, "message": "Template deleted successfully"}


@router.post("/{template_id}/use", response_model=dict)
async def use_template(
    template_id: str,
    repository: SqlAlchemyTemplateRepository = Depends(get_template_repository)
):
    """Increment usage count for a template."""
    exists = await repository.exists(template_id)
    
    if not exists:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    await repository.increment_usage_count(template_id)
    
    return {"success": True, "message": "Template usage count updated"}


@router.post("/{template_id}/preview", response_model=dict)
async def generate_template_preview(
    template_id: str,
    repository: SqlAlchemyTemplateRepository = Depends(get_template_repository)
):
    """Generate a preview of the template with sample data."""
    template = await repository.get_by_id(template_id)
    
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )
    
    # Generate sample preview data
    preview_data = {
        "template_id": template.id,
        "template_name": template.name,
        "preview": {
            "header": {
                "name": "John Doe",
                "title": "Senior Software Engineer",
                "email": "john.doe@example.com",
                "phone": "(555) 123-4567",
                "location": "San Francisco, CA"
            },
            "summary": "Experienced software engineer with 8+ years developing scalable web applications.",
            "experience": [
                {
                    "company": "Tech Corp",
                    "position": "Senior Software Engineer",
                    "dates": "2020 - Present",
                    "highlights": [
                        "Led development of microservices architecture",
                        "Mentored team of 5 junior developers"
                    ]
                }
            ],
            "skills": [
                "Python", "JavaScript", "React", "Node.js", "AWS", "Docker"
            ],
            "education": [
                {
                    "degree": "BS Computer Science",
                    "school": "University of California",
                    "year": "2015"
                }
            ]
        },
        "rendered_blocks": []
    }
    
    # Render blocks with sample data
    for block in template.blocks:
        rendered_block = {
            "id": block.id,
            "type": block.type,
            "content": block.content,
            "styles": block.styles.to_dict()
        }
        
        # Replace placeholders with sample data
        if isinstance(block.content, str) and "{{" in block.content:
            rendered_content = block.content
            rendered_content = rendered_content.replace("{{personal_info.full_name}}", "John Doe")
            rendered_content = rendered_content.replace("{{personal_info.email}}", "john.doe@example.com")
            rendered_content = rendered_content.replace("{{personal_info.phone}}", "(555) 123-4567")
            rendered_content = rendered_content.replace("{{personal_info.location}}", "San Francisco, CA")
            rendered_content = rendered_content.replace("{{personal_info.summary}}", preview_data["preview"]["summary"])
            rendered_block["content"] = rendered_content
        
        preview_data["rendered_blocks"].append(rendered_block)
    
    return preview_data