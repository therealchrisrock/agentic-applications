"""Command for processing resume uploads and extracting profile data."""
from typing import Optional
from pydantic import Field

from src.shared.application.base_command import BaseCommand


class ProcessResumeCommand(BaseCommand):
    """Command to process an uploaded resume and extract profile data."""
    user_id: str
    pdf_content: bytes
    filename: Optional[str] = None
    content_type: str = "application/pdf"
    file_size: int