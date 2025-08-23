#!/usr/bin/env python3
"""
Template Seeding Script

Seeds the database with professional resume templates for different industries.
"""
import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import sys

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from src.shared.infrastructure.database import init_database, get_database_session, close_database
from src.domains.template.domain.template_aggregate import ResumeTemplate, Block, BlockStyles, GlobalStyles
from src.domains.template.infrastructure.repositories.sqlalchemy_template_repository import SqlAlchemyTemplateRepository


class TemplateSeeder:
    """Seeds resume templates into the database."""
    
    def __init__(self):
        self.templates = []
    
    def create_software_engineer_template(self) -> dict:
        """Create a software engineer template."""
        return {
            'name': 'Software Engineer Pro',
            'description': 'Clean, technical layout optimized for software engineering roles with emphasis on skills and projects',
            'category': 'tech',
            'blocks': [
                {
                    'id': 'header-1',
                    'type': 'heading',
                    'content': '{{personal_info.full_name}}',
                    'styles': {
                        'fontSize': '32px',
                        'fontWeight': 'bold',
                        'textAlign': 'center',
                        'marginBottom': '8px'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info.full_name'
                },
                {
                    'id': 'contact-1',
                    'type': 'text',
                    'content': '{{personal_info.email}} | {{personal_info.phone}} | {{personal_info.location}}',
                    'styles': {
                        'fontSize': '14px',
                        'textAlign': 'center',
                        'color': '#666',
                        'marginBottom': '4px'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info'
                },
                {
                    'id': 'links-1',
                    'type': 'text',
                    'content': 'LinkedIn: {{personal_info.linkedin}} | GitHub: {{personal_info.github}}',
                    'styles': {
                        'fontSize': '14px',
                        'textAlign': 'center',
                        'color': '#0066cc',
                        'marginBottom': '20px'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info'
                },
                {
                    'id': 'separator-1',
                    'type': 'separator',
                    'content': '',
                    'styles': {
                        'borderTop': '2px solid #333',
                        'marginBottom': '20px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'summary-heading',
                    'type': 'heading',
                    'content': 'PROFESSIONAL SUMMARY',
                    'styles': {
                        'fontSize': '16px',
                        'fontWeight': 'bold',
                        'textTransform': 'uppercase',
                        'marginBottom': '12px',
                        'borderBottom': '1px solid #ddd',
                        'paddingBottom': '4px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'summary-content',
                    'type': 'text',
                    'content': '{{personal_info.summary}}',
                    'styles': {
                        'fontSize': '14px',
                        'lineHeight': '1.6',
                        'marginBottom': '20px'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info.summary'
                },
                {
                    'id': 'skills-heading',
                    'type': 'heading',
                    'content': 'TECHNICAL SKILLS',
                    'styles': {
                        'fontSize': '16px',
                        'fontWeight': 'bold',
                        'textTransform': 'uppercase',
                        'marginBottom': '12px',
                        'borderBottom': '1px solid #ddd',
                        'paddingBottom': '4px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'skills-content',
                    'type': 'list',
                    'content': '{{skills.technical}}',
                    'styles': {
                        'fontSize': '14px',
                        'marginBottom': '20px'
                    },
                    'metadata': {},
                    'placeholder_key': 'skills.technical'
                },
                {
                    'id': 'experience-heading',
                    'type': 'heading',
                    'content': 'PROFESSIONAL EXPERIENCE',
                    'styles': {
                        'fontSize': '16px',
                        'fontWeight': 'bold',
                        'textTransform': 'uppercase',
                        'marginBottom': '12px',
                        'borderBottom': '1px solid #ddd',
                        'paddingBottom': '4px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'experience-content',
                    'type': 'list',
                    'content': '{{work_experience}}',
                    'styles': {
                        'fontSize': '14px',
                        'marginBottom': '20px'
                    },
                    'metadata': {},
                    'placeholder_key': 'work_experience'
                },
                {
                    'id': 'education-heading',
                    'type': 'heading',
                    'content': 'EDUCATION',
                    'styles': {
                        'fontSize': '16px',
                        'fontWeight': 'bold',
                        'textTransform': 'uppercase',
                        'marginBottom': '12px',
                        'borderBottom': '1px solid #ddd',
                        'paddingBottom': '4px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'education-content',
                    'type': 'list',
                    'content': '{{education}}',
                    'styles': {
                        'fontSize': '14px',
                        'marginBottom': '20px'
                    },
                    'metadata': {},
                    'placeholder_key': 'education'
                }
            ],
            'global_styles': {
                'font_family': 'Arial, sans-serif',
                'primary_color': '#0066cc',
                'secondary_color': '#666666',
                'background_color': '#ffffff',
                'text_color': '#333333',
                'heading_color': '#000000',
                'page_margins': '40px',
                'section_spacing': '20px'
            },
            'is_public': True,
            'preview_image_url': None
        }
    
    def create_marketing_manager_template(self) -> dict:
        """Create a marketing manager template."""
        return {
            'name': 'Marketing Maven',
            'description': 'Creative, modern design focused on achievements and metrics for marketing professionals',
            'category': 'business',
            'blocks': [
                {
                    'id': 'header-1',
                    'type': 'heading',
                    'content': '{{personal_info.full_name}}',
                    'styles': {
                        'fontSize': '36px',
                        'fontWeight': '300',
                        'textAlign': 'left',
                        'color': '#2c3e50',
                        'marginBottom': '12px'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info.full_name'
                },
                {
                    'id': 'title-1',
                    'type': 'text',
                    'content': 'Marketing Manager',
                    'styles': {
                        'fontSize': '20px',
                        'fontWeight': '500',
                        'color': '#e74c3c',
                        'marginBottom': '16px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'contact-1',
                    'type': 'list',
                    'content': [
                        '{{personal_info.email}}',
                        '{{personal_info.phone}}',
                        '{{personal_info.location}}',
                        '{{personal_info.linkedin}}'
                    ],
                    'styles': {
                        'fontSize': '14px',
                        'color': '#7f8c8d',
                        'marginBottom': '24px',
                        'display': 'flex',
                        'gap': '20px'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info'
                },
                {
                    'id': 'summary-1',
                    'type': 'text',
                    'content': '{{personal_info.summary}}',
                    'styles': {
                        'fontSize': '15px',
                        'lineHeight': '1.8',
                        'color': '#34495e',
                        'marginBottom': '32px',
                        'fontStyle': 'italic'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info.summary'
                },
                {
                    'id': 'achievements-heading',
                    'type': 'heading',
                    'content': 'KEY ACHIEVEMENTS',
                    'styles': {
                        'fontSize': '18px',
                        'fontWeight': '600',
                        'color': '#2c3e50',
                        'marginBottom': '16px',
                        'borderLeft': '4px solid #e74c3c',
                        'paddingLeft': '12px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'achievements-list',
                    'type': 'list',
                    'content': [
                        'Increased brand awareness by 45% through strategic social media campaigns',
                        'Generated $2M in revenue through targeted email marketing initiatives',
                        'Reduced customer acquisition cost by 30% through optimization'
                    ],
                    'styles': {
                        'fontSize': '14px',
                        'lineHeight': '1.8',
                        'marginBottom': '32px',
                        'color': '#34495e'
                    },
                    'metadata': {}
                },
                {
                    'id': 'experience-heading',
                    'type': 'heading',
                    'content': 'EXPERIENCE',
                    'styles': {
                        'fontSize': '18px',
                        'fontWeight': '600',
                        'color': '#2c3e50',
                        'marginBottom': '16px',
                        'borderLeft': '4px solid #e74c3c',
                        'paddingLeft': '12px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'experience-content',
                    'type': 'list',
                    'content': '{{work_experience}}',
                    'styles': {
                        'fontSize': '14px',
                        'marginBottom': '32px'
                    },
                    'metadata': {},
                    'placeholder_key': 'work_experience'
                }
            ],
            'global_styles': {
                'font_family': "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
                'primary_color': '#e74c3c',
                'secondary_color': '#7f8c8d',
                'background_color': '#ffffff',
                'text_color': '#2c3e50',
                'heading_color': '#2c3e50',
                'page_margins': '50px',
                'section_spacing': '32px'
            },
            'is_public': True,
            'preview_image_url': None
        }
    
    def create_graphic_designer_template(self) -> dict:
        """Create a graphic designer template."""
        return {
            'name': 'Creative Canvas',
            'description': 'Portfolio-focused layout with visual elements for creative professionals',
            'category': 'creative',
            'blocks': [
                {
                    'id': 'header-1',
                    'type': 'heading',
                    'content': '{{personal_info.full_name}}',
                    'styles': {
                        'fontSize': '42px',
                        'fontWeight': '100',
                        'textAlign': 'center',
                        'letterSpacing': '3px',
                        'textTransform': 'uppercase',
                        'marginBottom': '8px'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info.full_name'
                },
                {
                    'id': 'title-1',
                    'type': 'text',
                    'content': 'GRAPHIC DESIGNER',
                    'styles': {
                        'fontSize': '16px',
                        'textAlign': 'center',
                        'letterSpacing': '2px',
                        'color': '#888',
                        'marginBottom': '24px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'creative-separator',
                    'type': 'separator',
                    'content': '',
                    'styles': {
                        'width': '100px',
                        'borderTop': '3px solid #ff6b6b',
                        'margin': '0 auto 24px auto'
                    },
                    'metadata': {}
                },
                {
                    'id': 'about-heading',
                    'type': 'heading',
                    'content': 'ABOUT',
                    'styles': {
                        'fontSize': '14px',
                        'fontWeight': 'bold',
                        'letterSpacing': '1px',
                        'marginBottom': '12px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'about-content',
                    'type': 'text',
                    'content': '{{personal_info.summary}}',
                    'styles': {
                        'fontSize': '14px',
                        'lineHeight': '1.8',
                        'marginBottom': '32px',
                        'color': '#555'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info.summary'
                },
                {
                    'id': 'portfolio-heading',
                    'type': 'heading',
                    'content': 'PORTFOLIO',
                    'styles': {
                        'fontSize': '14px',
                        'fontWeight': 'bold',
                        'letterSpacing': '1px',
                        'marginBottom': '12px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'portfolio-link',
                    'type': 'text',
                    'content': '{{personal_info.website}}',
                    'styles': {
                        'fontSize': '14px',
                        'color': '#ff6b6b',
                        'marginBottom': '32px'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info.website'
                },
                {
                    'id': 'skills-heading',
                    'type': 'heading',
                    'content': 'SKILLS',
                    'styles': {
                        'fontSize': '14px',
                        'fontWeight': 'bold',
                        'letterSpacing': '1px',
                        'marginBottom': '12px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'skills-grid',
                    'type': 'list',
                    'content': '{{skills.technical}}',
                    'styles': {
                        'display': 'grid',
                        'gridTemplateColumns': 'repeat(3, 1fr)',
                        'gap': '12px',
                        'fontSize': '13px',
                        'marginBottom': '32px'
                    },
                    'metadata': {},
                    'placeholder_key': 'skills.technical'
                }
            ],
            'global_styles': {
                'font_family': "'Helvetica Neue', Helvetica, Arial, sans-serif",
                'primary_color': '#ff6b6b',
                'secondary_color': '#888888',
                'background_color': '#fafafa',
                'text_color': '#333333',
                'heading_color': '#000000',
                'page_margins': '60px',
                'section_spacing': '32px'
            },
            'is_public': True,
            'preview_image_url': None
        }
    
    def create_academic_researcher_template(self) -> dict:
        """Create an academic researcher template."""
        return {
            'name': 'Academic Excellence',
            'description': 'Publication-focused layout for academic and research positions',
            'category': 'academic',
            'blocks': [
                {
                    'id': 'header-1',
                    'type': 'heading',
                    'content': '{{personal_info.full_name}}, Ph.D.',
                    'styles': {
                        'fontSize': '24px',
                        'fontWeight': 'bold',
                        'textAlign': 'center',
                        'marginBottom': '8px'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info.full_name'
                },
                {
                    'id': 'institution-1',
                    'type': 'text',
                    'content': 'Research Scientist',
                    'styles': {
                        'fontSize': '16px',
                        'textAlign': 'center',
                        'fontStyle': 'italic',
                        'marginBottom': '8px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'contact-info',
                    'type': 'text',
                    'content': '{{personal_info.email}} | {{personal_info.phone}}',
                    'styles': {
                        'fontSize': '12px',
                        'textAlign': 'center',
                        'marginBottom': '20px'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info'
                },
                {
                    'id': 'research-interests-heading',
                    'type': 'heading',
                    'content': 'Research Interests',
                    'styles': {
                        'fontSize': '16px',
                        'fontWeight': 'bold',
                        'marginTop': '24px',
                        'marginBottom': '12px',
                        'borderBottom': '1px solid #000',
                        'paddingBottom': '4px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'research-interests',
                    'type': 'text',
                    'content': '{{personal_info.summary}}',
                    'styles': {
                        'fontSize': '12px',
                        'lineHeight': '1.6',
                        'marginBottom': '20px'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info.summary'
                },
                {
                    'id': 'education-heading',
                    'type': 'heading',
                    'content': 'Education',
                    'styles': {
                        'fontSize': '16px',
                        'fontWeight': 'bold',
                        'marginTop': '24px',
                        'marginBottom': '12px',
                        'borderBottom': '1px solid #000',
                        'paddingBottom': '4px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'education-content',
                    'type': 'list',
                    'content': '{{education}}',
                    'styles': {
                        'fontSize': '12px',
                        'marginBottom': '20px'
                    },
                    'metadata': {},
                    'placeholder_key': 'education'
                },
                {
                    'id': 'publications-heading',
                    'type': 'heading',
                    'content': 'Selected Publications',
                    'styles': {
                        'fontSize': '16px',
                        'fontWeight': 'bold',
                        'marginTop': '24px',
                        'marginBottom': '12px',
                        'borderBottom': '1px solid #000',
                        'paddingBottom': '4px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'publications-list',
                    'type': 'list',
                    'content': [
                        'Author, A. (2023). "Title of Research Paper." Journal Name, 45(3), 123-145.',
                        'Author, A., & Colleague, B. (2022). "Another Research Paper." Conference Proceedings.',
                        'Author, A. (2021). "Book Chapter Title." In Book Title (pp. 45-67). Publisher.'
                    ],
                    'styles': {
                        'fontSize': '12px',
                        'lineHeight': '1.6',
                        'marginBottom': '20px'
                    },
                    'metadata': {}
                }
            ],
            'global_styles': {
                'font_family': "'Times New Roman', Times, serif",
                'primary_color': '#000000',
                'secondary_color': '#333333',
                'background_color': '#ffffff',
                'text_color': '#000000',
                'heading_color': '#000000',
                'page_margins': '1in',
                'section_spacing': '24px'
            },
            'is_public': True,
            'preview_image_url': None
        }
    
    def create_business_analyst_template(self) -> dict:
        """Create a business analyst template."""
        return {
            'name': 'Data-Driven Professional',
            'description': 'Metrics and KPI focused layout for business analysts',
            'category': 'business',
            'blocks': [
                {
                    'id': 'header-1',
                    'type': 'heading',
                    'content': '{{personal_info.full_name}}',
                    'styles': {
                        'fontSize': '28px',
                        'fontWeight': '600',
                        'color': '#1a5490',
                        'marginBottom': '4px'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info.full_name'
                },
                {
                    'id': 'title-1',
                    'type': 'text',
                    'content': 'Business Analyst',
                    'styles': {
                        'fontSize': '18px',
                        'color': '#666',
                        'marginBottom': '12px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'contact-bar',
                    'type': 'list',
                    'content': [
                        '📧 {{personal_info.email}}',
                        '📱 {{personal_info.phone}}',
                        '📍 {{personal_info.location}}',
                        '💼 {{personal_info.linkedin}}'
                    ],
                    'styles': {
                        'fontSize': '13px',
                        'display': 'flex',
                        'gap': '24px',
                        'color': '#555',
                        'marginBottom': '24px',
                        'paddingBottom': '12px',
                        'borderBottom': '2px solid #1a5490'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info'
                },
                {
                    'id': 'summary-heading',
                    'type': 'heading',
                    'content': 'PROFESSIONAL SUMMARY',
                    'styles': {
                        'fontSize': '14px',
                        'fontWeight': 'bold',
                        'color': '#1a5490',
                        'marginBottom': '8px',
                        'letterSpacing': '1px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'summary-content',
                    'type': 'text',
                    'content': '{{personal_info.summary}}',
                    'styles': {
                        'fontSize': '13px',
                        'lineHeight': '1.7',
                        'marginBottom': '24px'
                    },
                    'metadata': {},
                    'placeholder_key': 'personal_info.summary'
                },
                {
                    'id': 'metrics-heading',
                    'type': 'heading',
                    'content': 'KEY METRICS & ACHIEVEMENTS',
                    'styles': {
                        'fontSize': '14px',
                        'fontWeight': 'bold',
                        'color': '#1a5490',
                        'marginBottom': '8px',
                        'letterSpacing': '1px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'metrics-grid',
                    'type': 'list',
                    'content': [
                        '📊 Improved operational efficiency by 35%',
                        '💰 Identified $1.2M in cost savings',
                        '📈 Increased data accuracy by 98%',
                        '⚡ Reduced report generation time by 60%'
                    ],
                    'styles': {
                        'display': 'grid',
                        'gridTemplateColumns': 'repeat(2, 1fr)',
                        'gap': '12px',
                        'fontSize': '13px',
                        'marginBottom': '24px',
                        'backgroundColor': '#f8f9fa',
                        'padding': '16px',
                        'borderRadius': '4px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'skills-heading',
                    'type': 'heading',
                    'content': 'TECHNICAL PROFICIENCIES',
                    'styles': {
                        'fontSize': '14px',
                        'fontWeight': 'bold',
                        'color': '#1a5490',
                        'marginBottom': '8px',
                        'letterSpacing': '1px'
                    },
                    'metadata': {}
                },
                {
                    'id': 'skills-content',
                    'type': 'list',
                    'content': '{{skills.technical}}',
                    'styles': {
                        'fontSize': '13px',
                        'columns': '2',
                        'marginBottom': '24px'
                    },
                    'metadata': {},
                    'placeholder_key': 'skills.technical'
                }
            ],
            'global_styles': {
                'font_family': "'Calibri', 'Segoe UI', sans-serif",
                'primary_color': '#1a5490',
                'secondary_color': '#666666',
                'background_color': '#ffffff',
                'text_color': '#333333',
                'heading_color': '#1a5490',
                'page_margins': '40px',
                'section_spacing': '24px'
            },
            'is_public': True,
            'preview_image_url': None
        }
    
    def prepare_templates(self) -> List[dict]:
        """Prepare all template data."""
        return [
            self.create_software_engineer_template(),
            self.create_marketing_manager_template(),
            self.create_graphic_designer_template(),
            self.create_academic_researcher_template(),
            self.create_business_analyst_template()
        ]
    
    async def seed_templates(self):
        """Seed templates into the database."""
        # Initialize database
        await init_database()
        
        async for session in get_database_session():
            repository = SqlAlchemyTemplateRepository(session)
            
            # Prepare templates
            template_data_list = self.prepare_templates()
            
            for template_data in template_data_list:
                try:
                    # Create block objects
                    blocks = []
                    for block_data in template_data['blocks']:
                        # Convert camelCase style keys to snake_case for BlockStyles
                        styles_data = block_data.get('styles', {})
                        converted_styles = {}
                        
                        # Map common CSS properties to BlockStyles properties
                        style_mapping = {
                            'fontSize': 'font_size',
                            'font_size': 'font_size',
                            'fontWeight': 'font_weight',
                            'font_weight': 'font_weight',
                            'textAlign': 'text_align',
                            'text_align': 'text_align',
                            'lineHeight': 'line_height',
                            'line_height': 'line_height',
                            'color': 'color',
                            'backgroundColor': 'background_color',
                            'background_color': 'background_color',
                            'padding': 'padding',
                            'margin': 'margin',
                            'marginBottom': 'margin',
                            'marginTop': 'margin',
                            'paddingBottom': 'padding',
                            'paddingLeft': 'padding',
                        }
                        
                        for key, value in styles_data.items():
                            if key in style_mapping:
                                mapped_key = style_mapping[key]
                                # Special handling for margin/padding properties
                                if key in ['marginBottom', 'marginTop', 'paddingBottom', 'paddingLeft']:
                                    if key == 'marginBottom':
                                        converted_styles[mapped_key] = f'0 0 {value} 0'
                                    elif key == 'marginTop':
                                        converted_styles[mapped_key] = f'{value} 0 0 0'
                                    elif key == 'paddingBottom':
                                        converted_styles[mapped_key] = f'0 0 {value} 0'
                                    elif key == 'paddingLeft':
                                        converted_styles[mapped_key] = f'0 0 0 {value}'
                                elif mapped_key not in converted_styles:
                                    converted_styles[mapped_key] = value
                        
                        block_styles = BlockStyles(**converted_styles)
                        
                        # Add placeholder_key to metadata if present
                        metadata = block_data.get('metadata', {})
                        if 'placeholder_key' in block_data:
                            metadata['placeholder_key'] = block_data['placeholder_key']
                        
                        block = Block(
                            id=block_data['id'],
                            type=block_data['type'],
                            content=block_data['content'],
                            styles=block_styles,
                            metadata=metadata
                        )
                        blocks.append(block)
                    
                    # Create global styles
                    global_styles = GlobalStyles(**template_data['global_styles'])
                    
                    # Create template aggregate
                    template = ResumeTemplate.create(
                        name=template_data['name'],
                        description=template_data['description'],
                        category=template_data['category'],
                        blocks=blocks,
                        global_styles=global_styles,
                        is_public=template_data['is_public'],
                        preview_image_url=template_data.get('preview_image_url')
                    )
                    
                    # Save to database
                    await repository.save(template)
                    print(f"✅ Seeded template: {template_data['name']}")
                    
                except Exception as e:
                    print(f"❌ Failed to seed template {template_data['name']}: {str(e)}")
            
            # Commit all changes
            await session.commit()
        
        # Close database connection
        await close_database()
        print("\n🎉 Template seeding completed!")


async def main():
    """Main entry point."""
    seeder = TemplateSeeder()
    await seeder.seed_templates()


if __name__ == "__main__":
    asyncio.run(main())