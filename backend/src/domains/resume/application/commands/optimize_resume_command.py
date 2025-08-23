"""Command for optimizing resume for job matching."""
from pydantic import BaseModel


class OptimizeResumeCommand(BaseModel):
    """Command to optimize resume for specific job description."""
    
    resume_id: str
    job_description: str
    create_optimized_version: bool = False
    
    class Config:
        """Pydantic configuration."""
        frozen = True