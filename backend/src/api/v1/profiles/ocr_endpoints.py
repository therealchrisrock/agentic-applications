"""OCR endpoints for resume processing."""
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from typing import Dict, Any

from src.api.dependencies import get_current_user_id
from src.domains.profile.application.commands.process_resume_command import ProcessResumeCommand
from src.domains.profile.application.handlers.ocr_command_handler import OCRCommandHandler
from src.domains.profile.infrastructure.services.ocr_service import create_ocr_service
from src.shared.infrastructure.ai_service import create_ai_service
from src.config.settings import get_settings

router = APIRouter()


@router.post("/process-resume")
async def process_resume(
    file: UploadFile = File(...),
    current_user_id: str = Depends(get_current_user_id)
) -> JSONResponse:
    """
    Process an uploaded resume file and extract structured profile data.
    
    Args:
        file: PDF resume file
        current_user: Authenticated user information
        
    Returns:
        Structured profile data extracted from the resume
    """
    try:
        # Validate file type
        if not file.content_type == "application/pdf":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only PDF files are supported"
            )
        
        # Read file content
        pdf_content = await file.read()
        
        # Create dependencies
        settings = get_settings()
        ai_service = create_ai_service(settings)
        ocr_service = create_ocr_service(ai_service)
        ocr_handler = OCRCommandHandler(ocr_service)
        
        # Create and execute command
        command = ProcessResumeCommand(
            user_id=current_user_id,
            pdf_content=pdf_content,
            filename=file.filename or "unknown.pdf",
            content_type=file.content_type or "application/pdf",
            file_size=len(pdf_content)
        )
        
        command_result = await ocr_handler.handle(command)
        
        if command_result.success:
            # Get extracted data from handler
            extracted_data = ocr_handler.get_extracted_data()
            
            result = {
                "success": True,
                "data": extracted_data,
                "metadata": {
                    "filename": file.filename or "unknown.pdf",
                    "user_id": current_user_id
                }
            }
            
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content=result
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=command_result.message or "Failed to process resume"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error processing resume: {str(e)}"
        )


@router.get("/ocr/health")
async def ocr_health_check() -> Dict[str, str]:
    """Health check for OCR service."""
    try:
        settings = get_settings()
        
        # Check if AI service is configured
        ai_configured = bool(
            (settings.llm_provider == "openai" and settings.openai_api_key) or
            (settings.llm_provider == "anthropic" and settings.anthropic_api_key)
        )
        
        return {
            "status": "healthy" if ai_configured else "degraded",
            "ai_provider": settings.llm_provider,
            "ai_configured": ai_configured
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }