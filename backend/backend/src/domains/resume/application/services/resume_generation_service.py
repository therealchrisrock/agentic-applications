"""
Resume Generation Service
"""
from typing import Dict, Any, List, Optional
from dataclasses import dataclass

from backend.src.domains.template.domain.template_aggregate import ResumeTemplate
from backend.src.domains.profile.domain.profile_aggregate import UserProfile


@dataclass
class GenerationResult:
    """Result of resume generation"""
    success: bool
    structured_data: Dict[str, Any]
    rendered_blocks: List[Dict[str, Any]]
    generated_html: Optional[str] = None
    generated_css: Optional[str] = None
    errors: Optional[List[str]] = None


class ResumeGenerationService:
    """Service for generating resume content from templates and profiles"""

    async def generate_resume_content(
        self,
        template: ResumeTemplate,
        profile: UserProfile,
        customizations: Optional[Dict[str, Any]] = None
    ) -> GenerationResult:
        """Generate resume content from template and profile"""
        try:
            # Extract profile data into structured format
            structured_data = self._extract_profile_data(profile, customizations)
            
            # Generate rendered blocks using template
            rendered_blocks = self._render_template_blocks(template, structured_data)
            
            # Generate HTML and CSS
            generated_html = self._generate_html(template, rendered_blocks)
            generated_css = self._generate_css(template)
            
            return GenerationResult(
                success=True,
                structured_data=structured_data,
                rendered_blocks=rendered_blocks,
                generated_html=generated_html,
                generated_css=generated_css
            )
            
        except Exception as e:
            return GenerationResult(
                success=False,
                structured_data={},
                rendered_blocks=[],
                errors=[str(e)]
            )

    def _extract_profile_data(
        self, 
        profile: UserProfile, 
        customizations: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Extract and structure profile data for resume generation"""
        data = {
            'personal_info': {
                'full_name': profile.personal_info.full_name,
                'email': profile.personal_info.email,
                'phone_number': profile.personal_info.phone_number,
                'location': profile.personal_info.location,
                'website': profile.personal_info.website,
                'linkedin': profile.personal_info.linkedin,
                'github': profile.personal_info.github,
                'summary': profile.personal_info.summary
            },
            'education': [
                {
                    'institution': edu.institution,
                    'degree': edu.degree,
                    'field_of_study': edu.field_of_study,
                    'start_date': edu.start_date.isoformat() if edu.start_date else None,
                    'end_date': edu.end_date.isoformat() if edu.end_date else None,
                    'is_current': edu.is_current,
                    'description': edu.description,
                    'gpa': edu.gpa
                }
                for edu in profile.education
            ],
            'work_experience': [
                {
                    'company': work.company,
                    'position': work.position,
                    'location': work.location,
                    'start_date': work.start_date.isoformat() if work.start_date else None,
                    'end_date': work.end_date.isoformat() if work.end_date else None,
                    'is_current': work.is_current,
                    'description': work.description,
                    'achievements': work.achievements
                }
                for work in profile.work_experience
            ],
            'skills': [
                {
                    'name': skill.name,
                    'category': skill.category,
                    'level': skill.level
                }
                for skill in profile.skills
            ],
            'certifications': [
                {
                    'name': cert.name,
                    'issuer': cert.issuer,
                    'issue_date': cert.issue_date.isoformat() if cert.issue_date else None,
                    'expiration_date': cert.expiration_date.isoformat() if cert.expiration_date else None,
                    'credential_id': cert.credential_id,
                    'credential_url': cert.credential_url
                }
                for cert in profile.certifications
            ]
        }
        
        # Apply customizations if provided
        if customizations:
            data.update(customizations)
            
        return data

    def _render_template_blocks(
        self, 
        template: ResumeTemplate, 
        structured_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Render template blocks with profile data"""
        rendered_blocks = []
        
        for block in template.blocks:
            rendered_block = self._render_single_block(block, structured_data)
            rendered_blocks.append(rendered_block)
            
        return rendered_blocks

    def _render_single_block(
        self, 
        block, 
        structured_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Render a single template block"""
        rendered = block.to_dict()
        
        # Replace placeholders in content based on block type
        if block.type == 'text':
            rendered['content'] = self._replace_placeholders(
                str(block.content), 
                structured_data
            )
        elif block.type == 'heading':
            rendered['content'] = self._replace_placeholders(
                str(block.content), 
                structured_data
            )
        elif block.type == 'list':
            if isinstance(block.content, str):
                rendered['content'] = self._replace_placeholders(
                    block.content, 
                    structured_data
                )
            elif isinstance(block.content, list):
                rendered['content'] = [
                    self._replace_placeholders(str(item), structured_data)
                    for item in block.content
                ]
        elif block.type == 'column':
            if isinstance(block.content, list):
                rendered['content'] = [
                    self._render_single_block(sub_block, structured_data)
                    for sub_block in block.content
                ]
                
        return rendered

    def _replace_placeholders(self, content: str, data: Dict[str, Any]) -> str:
        """Replace placeholders in content with actual data"""
        # Simple placeholder replacement - could be enhanced with more sophisticated templating
        placeholders = {
            '{{full_name}}': data.get('personal_info', {}).get('full_name', ''),
            '{{email}}': data.get('personal_info', {}).get('email', ''),
            '{{phone_number}}': data.get('personal_info', {}).get('phone_number', ''),
            '{{location}}': data.get('personal_info', {}).get('location', ''),
            '{{website}}': data.get('personal_info', {}).get('website', ''),
            '{{linkedin}}': data.get('personal_info', {}).get('linkedin', ''),
            '{{github}}': data.get('personal_info', {}).get('github', ''),
            '{{summary}}': data.get('personal_info', {}).get('summary', '')
        }
        
        for placeholder, value in placeholders.items():
            if value:
                content = content.replace(placeholder, str(value))
            else:
                content = content.replace(placeholder, '')
                
        return content

    def _generate_html(
        self, 
        template: ResumeTemplate, 
        rendered_blocks: List[Dict[str, Any]]
    ) -> str:
        """Generate HTML from rendered blocks"""
        html_parts = ['<div class="resume">']
        
        for block in rendered_blocks:
            html_parts.append(self._block_to_html(block))
            
        html_parts.append('</div>')
        return '\n'.join(html_parts)

    def _block_to_html(self, block: Dict[str, Any]) -> str:
        """Convert a rendered block to HTML"""
        block_type = block.get('type', 'text')
        content = block.get('content', '')
        styles = block.get('styles', {})
        block_id = block.get('id', '')
        
        # Create style attribute from styles
        style_attr = self._styles_to_css_string(styles)
        
        if block_type == 'heading':
            return f'<h2 id="{block_id}" style="{style_attr}">{content}</h2>'
        elif block_type == 'text':
            return f'<p id="{block_id}" style="{style_attr}">{content}</p>'
        elif block_type == 'list':
            if isinstance(content, list):
                list_items = ''.join([f'<li>{item}</li>' for item in content])
                return f'<ul id="{block_id}" style="{style_attr}">{list_items}</ul>'
            else:
                return f'<p id="{block_id}" style="{style_attr}">{content}</p>'
        elif block_type == 'separator':
            return f'<hr id="{block_id}" style="{style_attr}"/>'
        elif block_type == 'column':
            if isinstance(content, list):
                column_content = ''.join([self._block_to_html(sub_block) for sub_block in content])
                return f'<div id="{block_id}" class="column" style="{style_attr}">{column_content}</div>'
        
        return f'<div id="{block_id}" style="{style_attr}">{content}</div>'

    def _styles_to_css_string(self, styles: Dict[str, Any]) -> str:
        """Convert styles dictionary to CSS string"""
        css_parts = []
        for key, value in styles.items():
            if value:
                # Convert camelCase to kebab-case
                css_key = ''.join(['-' + c.lower() if c.isupper() else c for c in key]).lstrip('-')
                css_parts.append(f'{css_key}: {value}')
        return '; '.join(css_parts)

    def _generate_css(self, template: ResumeTemplate) -> str:
        """Generate CSS from template global styles"""
        global_styles = template.global_styles
        
        css = f"""
        .resume {{
            font-family: {global_styles.font_family};
            color: {global_styles.text_color};
            background-color: {global_styles.background_color};
            margin: {global_styles.page_margins};
        }}
        
        .resume h1, .resume h2, .resume h3 {{
            color: {global_styles.heading_color};
        }}
        
        .resume .section {{
            margin-bottom: {global_styles.section_spacing};
        }}
        
        .resume .column {{
            display: inline-block;
            vertical-align: top;
        }}
        """
        
        return css.strip()