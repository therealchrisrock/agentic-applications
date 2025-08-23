"""
Resume Export Service
"""
from typing import Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import json
import uuid

from backend.src.domains.resume.domain.resume_aggregate import Resume, ExportFormat


@dataclass
class ExportResult:
    """Result of resume export"""
    success: bool
    file_path: Optional[str] = None
    download_url: Optional[str] = None
    expires_at: Optional[datetime] = None
    error_message: Optional[str] = None


class ResumeExportService:
    """Service for exporting resumes to different formats"""

    def __init__(self, export_base_path: str = "/tmp/exports", base_url: str = "https://api.example.com"):
        self.export_base_path = export_base_path
        self.base_url = base_url

    async def export_resume(
        self,
        resume: Resume,
        format: ExportFormat,
        include_private_notes: bool = False,
        custom_filename: Optional[str] = None
    ) -> ExportResult:
        """Export resume in specified format"""
        try:
            # Generate filename
            filename = self._generate_filename(resume, format, custom_filename)
            file_path = f"{self.export_base_path}/{filename}"
            
            # Export based on format
            if format == ExportFormat.JSON:
                success = await self._export_to_json(resume, file_path, include_private_notes)
            elif format == ExportFormat.HTML:
                success = await self._export_to_html(resume, file_path)
            elif format == ExportFormat.PDF:
                success = await self._export_to_pdf(resume, file_path)
            elif format == ExportFormat.DOCX:
                success = await self._export_to_docx(resume, file_path)
            else:
                return ExportResult(
                    success=False,
                    error_message=f"Unsupported export format: {format.value}"
                )
            
            if success:
                # Generate download URL and expiration
                download_url = f"{self.base_url}/downloads/{filename}"
                expires_at = datetime.utcnow() + timedelta(days=7)  # 7 days expiration
                
                return ExportResult(
                    success=True,
                    file_path=file_path,
                    download_url=download_url,
                    expires_at=expires_at
                )
            else:
                return ExportResult(
                    success=False,
                    error_message="Failed to export resume"
                )
                
        except Exception as e:
            return ExportResult(
                success=False,
                error_message=str(e)
            )

    def _generate_filename(
        self, 
        resume: Resume, 
        format: ExportFormat, 
        custom_filename: Optional[str] = None
    ) -> str:
        """Generate filename for exported resume"""
        if custom_filename:
            base_name = custom_filename
        else:
            # Sanitize resume title for filename
            safe_title = "".join(c for c in resume.title if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_title = safe_title.replace(' ', '_')
            base_name = f"{safe_title}_{resume.id[:8]}"
        
        # Add timestamp to make filename unique
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        extension = format.value
        
        return f"{base_name}_{timestamp}.{extension}"

    async def _export_to_json(
        self, 
        resume: Resume, 
        file_path: str, 
        include_private_notes: bool
    ) -> bool:
        """Export resume as JSON"""
        try:
            resume_data = resume.to_dict()
            
            if not include_private_notes:
                # Remove private notes from metadata
                if 'metadata' in resume_data:
                    resume_data['metadata'].pop('customNotes', None)
                    
                # Remove private notes from structured data
                if 'content' in resume_data and 'structuredData' in resume_data['content']:
                    structured_data = resume_data['content']['structuredData']
                    if 'private_notes' in structured_data:
                        structured_data.pop('private_notes')
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(resume_data, f, indent=2, ensure_ascii=False)
            
            return True
            
        except Exception:
            return False

    async def _export_to_html(self, resume: Resume, file_path: str) -> bool:
        """Export resume as standalone HTML"""
        try:
            html_content = self._generate_standalone_html(resume)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
                
            return True
            
        except Exception:
            return False

    async def _export_to_pdf(self, resume: Resume, file_path: str) -> bool:
        """Export resume as PDF"""
        try:
            # TODO: Implement PDF generation
            # This would typically use a library like weasyprint, pdfkit, or reportlab
            # For now, return False to indicate not implemented
            return False
            
        except Exception:
            return False

    async def _export_to_docx(self, resume: Resume, file_path: str) -> bool:
        """Export resume as DOCX"""
        try:
            # TODO: Implement DOCX generation
            # This would typically use python-docx library
            # For now, return False to indicate not implemented
            return False
            
        except Exception:
            return False

    def _generate_standalone_html(self, resume: Resume) -> str:
        """Generate standalone HTML with embedded CSS"""
        html_content = resume.content.generated_html or "<div>No HTML content available</div>"
        css_content = resume.content.generated_css or ""
        
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{resume.title}</title>
    <style>
        {css_content}
        body {{
            margin: 0;
            padding: 20px;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }}
        .export-header {{
            text-align: center;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 1px solid #eee;
        }}
        .export-footer {{
            text-align: center;
            margin-top: 20px;
            padding-top: 10px;
            border-top: 1px solid #eee;
            font-size: 0.8em;
            color: #666;
        }}
    </style>
</head>
<body>
    <div class="export-header">
        <h1>{resume.title}</h1>
    </div>
    
    {html_content}
    
    <div class="export-footer">
        <p>Generated on {datetime.utcnow().strftime('%B %d, %Y')}</p>
    </div>
</body>
</html>
        """.strip()