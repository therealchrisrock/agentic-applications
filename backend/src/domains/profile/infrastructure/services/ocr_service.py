"""OCR service for extracting structured profile data from resume documents."""
import json
import fitz  # PyMuPDF
from typing import Dict, Any, List, Optional, BinaryIO
from io import BytesIO
from datetime import datetime

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, ValidationError

from src.shared.infrastructure.ai_service import AIService


class PersonalInfo(BaseModel):
    """Personal information extracted from resume."""
    full_name: Optional[str] = None
    email: Optional[str] = None
    phone_number: Optional[str] = None
    location: Optional[str] = None
    website: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    summary: Optional[str] = None


class WorkExperience(BaseModel):
    """Work experience entry."""
    company: str
    position: str
    location: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    is_current: bool = False
    description: Optional[str] = None
    achievements: Optional[str] = None


class Education(BaseModel):
    """Education entry."""
    institution: str
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    is_current: bool = False
    description: Optional[str] = None
    gpa: Optional[str] = None


class Skill(BaseModel):
    """Skill entry."""
    name: str
    category: str = "technical"  # technical, soft, language
    level: Optional[str] = None  # beginner, intermediate, advanced, expert


class Certification(BaseModel):
    """Certification entry."""
    name: str
    issuer: str
    issue_date: Optional[str] = None
    expiration_date: Optional[str] = None
    credential_id: Optional[str] = None
    credential_url: Optional[str] = None


class ResumeData(BaseModel):
    """Complete structured resume data."""
    personal_info: PersonalInfo
    work_experience: List[WorkExperience] = []
    education: List[Education] = []
    skills: List[Skill] = []
    certifications: List[Certification] = []


class OCRService:
    """Service for extracting structured data from resume documents using AI."""
    
    def __init__(self, ai_service: AIService):
        self.ai_service = ai_service
        
    async def extract_text_from_pdf(self, pdf_content: bytes) -> str:
        """Extract text from PDF content using PyMuPDF."""
        try:
            # Open PDF from bytes
            pdf_document = fitz.open(stream=pdf_content, filetype="pdf")
            
            text_content = []
            for page_num in range(pdf_document.page_count):
                page = pdf_document[page_num]
                text = page.get_text()
                if text.strip():
                    text_content.append(text)
            
            pdf_document.close()
            
            full_text = "\n\n".join(text_content)
            
            if not full_text.strip():
                raise ValueError("No text content found in PDF")
                
            return full_text
            
        except Exception as e:
            raise ValueError(f"Failed to extract text from PDF: {str(e)}")
    
    async def parse_resume_text(self, text: str) -> ResumeData:
        """Parse resume text into structured data using AI."""
        system_prompt = """You are an expert resume parser. Extract and structure the following resume text into a JSON object with the exact format shown below. Be as accurate as possible, and if information is missing or unclear, use null for that field.

Extract the information and return it in this JSON format:

{
  "personal_info": {
    "full_name": "string or null",
    "email": "string or null", 
    "phone_number": "string or null",
    "location": "string or null",
    "website": "string or null",
    "linkedin": "string or null",
    "github": "string or null",
    "summary": "string or null"
  },
  "work_experience": [
    {
      "company": "string",
      "position": "string", 
      "location": "string or null",
      "start_date": "YYYY-MM-DD or null",
      "end_date": "YYYY-MM-DD or null",
      "is_current": boolean,
      "description": "string or null",
      "achievements": "string or null"
    }
  ],
  "education": [
    {
      "institution": "string",
      "degree": "string or null",
      "field_of_study": "string or null", 
      "start_date": "YYYY-MM-DD or null",
      "end_date": "YYYY-MM-DD or null",
      "is_current": boolean,
      "description": "string or null",
      "gpa": "string or null"
    }
  ],
  "skills": [
    {
      "name": "string",
      "category": "technical|soft|language",
      "level": "beginner|intermediate|advanced|expert or null"
    }
  ],
  "certifications": [
    {
      "name": "string",
      "issuer": "string",
      "issue_date": "YYYY-MM-DD or null",
      "expiration_date": "YYYY-MM-DD or null",
      "credential_id": "string or null",
      "credential_url": "string or null"
    }
  ]
}

Important guidelines:
- For dates, use ISO format (YYYY-MM-DD) or null if unavailable
- For skills, categorize as "technical", "soft", or "language" 
- For skill levels, use "beginner", "intermediate", "advanced", or "expert"
- If you can't determine a skill's category or level, use "technical" as default category and null for level
- For work experience, set is_current to true if the position is ongoing
- For education, set is_current to true if currently enrolled
- Be conservative - only include information you can clearly identify
- Return ONLY the JSON, no additional text or formatting"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Please extract structured data from this resume text:\n\n{text}")
        ]
        
        # Use the existing AI service to get structured response
        chain = self.ai_service.llm | self.ai_service.output_parser
        response = await chain.ainvoke(messages)
        
        try:
            # Parse JSON response
            parsed_data = json.loads(response)
            
            # Validate and structure using Pydantic
            resume_data = ResumeData(**parsed_data)
            
            return resume_data
            
        except (json.JSONDecodeError, ValidationError) as e:
            raise ValueError(f"Failed to parse AI response into structured data: {str(e)}")
    
    async def process_pdf_resume(self, pdf_content: bytes) -> ResumeData:
        """Process a PDF resume file and return structured data."""
        # Validate PDF size (max 10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        if len(pdf_content) > max_size:
            raise ValueError("PDF file too large. Maximum size is 10MB.")
        
        # Extract text from PDF
        extracted_text = await self.extract_text_from_pdf(pdf_content)
        
        # Parse text into structured data
        resume_data = await self.parse_resume_text(extracted_text)
        
        return resume_data
    
    def validate_pdf_file(self, content_type: str, file_size: int) -> None:
        """Validate PDF file before processing."""
        if content_type != "application/pdf":
            raise ValueError("Only PDF files are supported")
        
        if file_size > 10 * 1024 * 1024:  # 10MB
            raise ValueError("File size too large. Maximum size is 10MB.")
        
        if file_size == 0:
            raise ValueError("Empty file received")


def create_ocr_service(ai_service: AIService) -> OCRService:
    """Factory function for creating OCR service."""
    return OCRService(ai_service)