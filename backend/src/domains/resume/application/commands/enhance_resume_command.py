"""Command for enhancing resume content."""
from typing import Optional
from pydantic import BaseModel


class EnhanceResumeCommand(BaseModel):
    """Command to enhance resume content using AI."""
    
    resume_id: str
    job_description: Optional[str] = None
    tone: Optional[str] = "professional"
    
    class Config:
        """Pydantic configuration."""
        frozen = True