"""Handler for OCR-related commands."""
from typing import Dict, Any

from src.shared.application.base_handler import BaseCommandHandler, CommandResult
from src.domains.profile.application.commands.process_resume_command import ProcessResumeCommand
from src.domains.profile.infrastructure.services.ocr_service import OCRService
from src.shared.infrastructure.ai_service import AIService


class OCRCommandHandler(BaseCommandHandler[ProcessResumeCommand]):
    """Handler for processing resume uploads and extracting profile data."""
    
    def __init__(self, ocr_service: OCRService):
        self.ocr_service = ocr_service
        self._extracted_data: Dict[str, Any] = {}
    
    async def handle(self, command: ProcessResumeCommand) -> CommandResult:
        """Process the resume and extract structured profile data."""
        try:
            # Validate the uploaded file
            self.ocr_service.validate_pdf_file(
                content_type=command.content_type,
                file_size=command.file_size
            )
            
            # Process the PDF and extract structured data
            resume_data = await self.ocr_service.process_pdf_resume(command.pdf_content)
            
            # Store extracted data for retrieval by endpoint
            self._extracted_data = {
                "personal_info": resume_data.personal_info.model_dump(),
                "work_experience": [exp.model_dump() for exp in resume_data.work_experience],
                "education": [edu.model_dump() for edu in resume_data.education],
                "skills": [skill.model_dump() for skill in resume_data.skills],
                "certifications": [cert.model_dump() for cert in resume_data.certifications],
            }
            
            return CommandResult(
                success=True,
                message="Resume processed successfully"
            )
            
        except ValueError as e:
            return CommandResult(
                success=False,
                message=str(e)
            )
        except Exception as e:
            return CommandResult(
                success=False,
                message=f"Failed to process resume: {str(e)}"
            )
    
    def get_extracted_data(self) -> Dict[str, Any]:
        """Get the extracted data from the last processing operation."""
        return self._extracted_data