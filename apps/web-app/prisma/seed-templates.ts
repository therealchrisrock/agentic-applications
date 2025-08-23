import { PrismaClient } from '@prisma/client';

const prisma = new PrismaClient();

// Block interface for type safety
interface Block {
  id: string;
  type: 'text' | 'heading' | 'list' | 'column' | 'separator';
  content: string | string[] | Block[];
  styles: {
    fontSize?: string;
    fontWeight?: string;
    color?: string;
    backgroundColor?: string;
    padding?: string;
    margin?: string;
    textAlign?: 'left' | 'center' | 'right';
    lineHeight?: string;
    [key: string]: any;
  };
  metadata?: Record<string, any>;
}

// Resume template data with correct Block format
const resumeTemplates = [
  {
    name: "Software Engineer Pro",
    description: "Clean, technical layout optimized for software engineering roles with emphasis on skills and projects",
    category: "tech",
    blocks: JSON.stringify([
      {
        id: 'header-name',
        type: 'heading',
        content: '{{personal_info.full_name}}',
        styles: {
          fontSize: '32px',
          fontWeight: 'bold',
          textAlign: 'center',
          marginBottom: '8px'
        }
      },
      {
        id: 'header-contact',
        type: 'text',
        content: '{{personal_info.email}} | {{personal_info.phone}} | {{personal_info.location}}',
        styles: {
          fontSize: '14px',
          textAlign: 'center',
          color: '#666',
          marginBottom: '4px'
        }
      },
      {
        id: 'header-links',
        type: 'text',
        content: 'LinkedIn: {{personal_info.linkedin}} | GitHub: {{personal_info.github}}',
        styles: {
          fontSize: '14px',
          textAlign: 'center',
          color: '#0066cc',
          marginBottom: '20px'
        }
      },
      {
        id: 'separator-1',
        type: 'separator',
        content: '',
        styles: {
          borderTop: '2px solid #333',
          marginBottom: '20px'
        }
      },
      {
        id: 'summary-heading',
        type: 'heading',
        content: 'PROFESSIONAL SUMMARY',
        styles: {
          fontSize: '16px',
          fontWeight: 'bold',
          textTransform: 'uppercase',
          marginBottom: '12px',
          borderBottom: '1px solid #ddd',
          paddingBottom: '4px'
        }
      },
      {
        id: 'summary-content',
        type: 'text',
        content: '{{personal_info.summary}}',
        styles: {
          fontSize: '14px',
          lineHeight: '1.6',
          marginBottom: '20px'
        },
        metadata: { placeholder_key: 'personal_info.summary' }
      },
      {
        id: 'skills-heading',
        type: 'heading',
        content: 'TECHNICAL SKILLS',
        styles: {
          fontSize: '16px',
          fontWeight: 'bold',
          textTransform: 'uppercase',
          marginBottom: '12px',
          borderBottom: '1px solid #ddd',
          paddingBottom: '4px'
        }
      },
      {
        id: 'skills-content',
        type: 'list',
        content: '{{skills.technical}}',
        styles: {
          fontSize: '14px',
          marginBottom: '20px'
        },
        metadata: { placeholder_key: 'skills.technical' }
      },
      {
        id: 'experience-heading',
        type: 'heading',
        content: 'PROFESSIONAL EXPERIENCE',
        styles: {
          fontSize: '16px',
          fontWeight: 'bold',
          textTransform: 'uppercase',
          marginBottom: '12px',
          borderBottom: '1px solid #ddd',
          paddingBottom: '4px'
        }
      },
      {
        id: 'experience-content',
        type: 'list',
        content: '{{work_experience}}',
        styles: {
          fontSize: '14px',
          marginBottom: '20px'
        },
        metadata: { placeholder_key: 'work_experience' }
      },
      {
        id: 'education-heading',
        type: 'heading',
        content: 'EDUCATION',
        styles: {
          fontSize: '16px',
          fontWeight: 'bold',
          textTransform: 'uppercase',
          marginBottom: '12px',
          borderBottom: '1px solid #ddd',
          paddingBottom: '4px'
        }
      },
      {
        id: 'education-content',
        type: 'list',
        content: '{{education}}',
        styles: {
          fontSize: '14px',
          marginBottom: '20px'
        },
        metadata: { placeholder_key: 'education' }
      }
    ] as Block[]),
    globalStyles: JSON.stringify({
      fontFamily: 'Arial, sans-serif',
      primaryColor: '#0066cc',
      secondaryColor: '#666666',
      backgroundColor: '#ffffff',
      textColor: '#333333',
      headingColor: '#000000',
      pageMargins: '40px',
      sectionSpacing: '20px'
    }),
    previewImageUrl: '/templates/software-engineer-pro.png'
  },

  {
    name: "Marketing Maven",
    description: "Creative, modern design focused on achievements and metrics for marketing professionals",
    category: "business",
    blocks: JSON.stringify([
      {
        id: 'header-name',
        type: 'heading',
        content: '{{personal_info.full_name}}',
        styles: {
          fontSize: '36px',
          fontWeight: '300',
          textAlign: 'left',
          color: '#2c3e50',
          marginBottom: '12px'
        }
      },
      {
        id: 'header-title',
        type: 'text',
        content: 'Marketing Manager',
        styles: {
          fontSize: '20px',
          fontWeight: '500',
          color: '#e74c3c',
          marginBottom: '16px'
        }
      },
      {
        id: 'header-contact',
        type: 'text',
        content: '{{personal_info.email}} • {{personal_info.phone}} • {{personal_info.location}} • {{personal_info.linkedin}}',
        styles: {
          fontSize: '14px',
          color: '#7f8c8d',
          marginBottom: '24px'
        }
      },
      {
        id: 'summary-content',
        type: 'text',
        content: '{{personal_info.summary}}',
        styles: {
          fontSize: '15px',
          lineHeight: '1.8',
          color: '#34495e',
          marginBottom: '32px',
          fontStyle: 'italic'
        },
        metadata: { placeholder_key: 'personal_info.summary' }
      },
      {
        id: 'achievements-heading',
        type: 'heading',
        content: 'KEY ACHIEVEMENTS',
        styles: {
          fontSize: '18px',
          fontWeight: '600',
          color: '#2c3e50',
          marginBottom: '16px',
          borderLeft: '4px solid #e74c3c',
          paddingLeft: '12px'
        }
      },
      {
        id: 'achievements-list',
        type: 'list',
        content: [
          'Increased brand awareness by 45% through strategic social media campaigns',
          'Generated $2M in revenue through targeted email marketing initiatives',
          'Reduced customer acquisition cost by 30% through optimization'
        ],
        styles: {
          fontSize: '14px',
          lineHeight: '1.8',
          marginBottom: '32px',
          color: '#34495e'
        }
      },
      {
        id: 'experience-heading',
        type: 'heading',
        content: 'EXPERIENCE',
        styles: {
          fontSize: '18px',
          fontWeight: '600',
          color: '#2c3e50',
          marginBottom: '16px',
          borderLeft: '4px solid #e74c3c',
          paddingLeft: '12px'
        }
      },
      {
        id: 'experience-content',
        type: 'list',
        content: '{{work_experience}}',
        styles: {
          fontSize: '14px',
          marginBottom: '32px'
        },
        metadata: { placeholder_key: 'work_experience' }
      }
    ] as Block[]),
    globalStyles: JSON.stringify({
      fontFamily: "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif",
      primaryColor: '#e74c3c',
      secondaryColor: '#7f8c8d',
      backgroundColor: '#ffffff',
      textColor: '#2c3e50',
      headingColor: '#2c3e50',
      pageMargins: '50px',
      sectionSpacing: '32px'
    }),
    previewImageUrl: '/templates/marketing-maven.png'
  },

  {
    name: "Creative Canvas",
    description: "Portfolio-focused layout with visual elements for creative professionals",
    category: "creative",
    blocks: JSON.stringify([
      {
        id: 'header-name',
        type: 'heading',
        content: '{{personal_info.full_name}}',
        styles: {
          fontSize: '42px',
          fontWeight: '100',
          textAlign: 'center',
          letterSpacing: '3px',
          textTransform: 'uppercase',
          marginBottom: '8px'
        }
      },
      {
        id: 'header-title',
        type: 'text',
        content: 'GRAPHIC DESIGNER',
        styles: {
          fontSize: '16px',
          textAlign: 'center',
          letterSpacing: '2px',
          color: '#888',
          marginBottom: '24px'
        }
      },
      {
        id: 'creative-separator',
        type: 'separator',
        content: '',
        styles: {
          width: '100px',
          borderTop: '3px solid #ff6b6b',
          margin: '0 auto 24px auto'
        }
      },
      {
        id: 'about-heading',
        type: 'heading',
        content: 'ABOUT',
        styles: {
          fontSize: '14px',
          fontWeight: 'bold',
          letterSpacing: '1px',
          marginBottom: '12px'
        }
      },
      {
        id: 'about-content',
        type: 'text',
        content: '{{personal_info.summary}}',
        styles: {
          fontSize: '14px',
          lineHeight: '1.8',
          marginBottom: '32px',
          color: '#555'
        },
        metadata: { placeholder_key: 'personal_info.summary' }
      },
      {
        id: 'portfolio-heading',
        type: 'heading',
        content: 'PORTFOLIO',
        styles: {
          fontSize: '14px',
          fontWeight: 'bold',
          letterSpacing: '1px',
          marginBottom: '12px'
        }
      },
      {
        id: 'portfolio-link',
        type: 'text',
        content: '{{personal_info.website}}',
        styles: {
          fontSize: '14px',
          color: '#ff6b6b',
          marginBottom: '32px'
        },
        metadata: { placeholder_key: 'personal_info.website' }
      },
      {
        id: 'skills-heading',
        type: 'heading',
        content: 'SKILLS',
        styles: {
          fontSize: '14px',
          fontWeight: 'bold',
          letterSpacing: '1px',
          marginBottom: '12px'
        }
      },
      {
        id: 'skills-content',
        type: 'list',
        content: '{{skills.technical}}',
        styles: {
          fontSize: '13px',
          marginBottom: '32px'
        },
        metadata: { placeholder_key: 'skills.technical' }
      }
    ] as Block[]),
    globalStyles: JSON.stringify({
      fontFamily: "'Helvetica Neue', Helvetica, Arial, sans-serif",
      primaryColor: '#ff6b6b',
      secondaryColor: '#888888',
      backgroundColor: '#fafafa',
      textColor: '#333333',
      headingColor: '#000000',
      pageMargins: '60px',
      sectionSpacing: '32px'
    }),
    previewImageUrl: '/templates/creative-canvas.png'
  },

  {
    name: "Academic Excellence",
    description: "Publication-focused layout for academic and research positions",
    category: "academic",
    blocks: JSON.stringify([
      {
        id: 'header-name',
        type: 'heading',
        content: '{{personal_info.full_name}}, Ph.D.',
        styles: {
          fontSize: '24px',
          fontWeight: 'bold',
          textAlign: 'center',
          marginBottom: '8px'
        }
      },
      {
        id: 'header-title',
        type: 'text',
        content: 'Research Scientist',
        styles: {
          fontSize: '16px',
          textAlign: 'center',
          fontStyle: 'italic',
          marginBottom: '8px'
        }
      },
      {
        id: 'header-contact',
        type: 'text',
        content: '{{personal_info.email}} | {{personal_info.phone}}',
        styles: {
          fontSize: '12px',
          textAlign: 'center',
          marginBottom: '20px'
        }
      },
      {
        id: 'research-interests-heading',
        type: 'heading',
        content: 'Research Interests',
        styles: {
          fontSize: '16px',
          fontWeight: 'bold',
          marginTop: '24px',
          marginBottom: '12px',
          borderBottom: '1px solid #000',
          paddingBottom: '4px'
        }
      },
      {
        id: 'research-interests-content',
        type: 'text',
        content: '{{personal_info.summary}}',
        styles: {
          fontSize: '12px',
          lineHeight: '1.6',
          marginBottom: '20px'
        },
        metadata: { placeholder_key: 'personal_info.summary' }
      },
      {
        id: 'education-heading',
        type: 'heading',
        content: 'Education',
        styles: {
          fontSize: '16px',
          fontWeight: 'bold',
          marginTop: '24px',
          marginBottom: '12px',
          borderBottom: '1px solid #000',
          paddingBottom: '4px'
        }
      },
      {
        id: 'education-content',
        type: 'list',
        content: '{{education}}',
        styles: {
          fontSize: '12px',
          marginBottom: '20px'
        },
        metadata: { placeholder_key: 'education' }
      },
      {
        id: 'publications-heading',
        type: 'heading',
        content: 'Selected Publications',
        styles: {
          fontSize: '16px',
          fontWeight: 'bold',
          marginTop: '24px',
          marginBottom: '12px',
          borderBottom: '1px solid #000',
          paddingBottom: '4px'
        }
      },
      {
        id: 'publications-list',
        type: 'list',
        content: [
          'Author, A. (2023). "Title of Research Paper." Journal Name, 45(3), 123-145.',
          'Author, A., & Colleague, B. (2022). "Another Research Paper." Conference Proceedings.',
          'Author, A. (2021). "Book Chapter Title." In Book Title (pp. 45-67). Publisher.'
        ],
        styles: {
          fontSize: '12px',
          lineHeight: '1.6',
          marginBottom: '20px'
        }
      }
    ] as Block[]),
    globalStyles: JSON.stringify({
      fontFamily: "'Times New Roman', Times, serif",
      primaryColor: '#000000',
      secondaryColor: '#333333',
      backgroundColor: '#ffffff',
      textColor: '#000000',
      headingColor: '#000000',
      pageMargins: '1in',
      sectionSpacing: '24px'
    }),
    previewImageUrl: '/templates/academic-excellence.png'
  },

  {
    name: "Data-Driven Professional",
    description: "Metrics and KPI focused layout for business analysts",
    category: "business",
    blocks: JSON.stringify([
      {
        id: 'header-name',
        type: 'heading',
        content: '{{personal_info.full_name}}',
        styles: {
          fontSize: '28px',
          fontWeight: '600',
          color: '#1a5490',
          marginBottom: '4px'
        }
      },
      {
        id: 'header-title',
        type: 'text',
        content: 'Business Analyst',
        styles: {
          fontSize: '18px',
          color: '#666',
          marginBottom: '12px'
        }
      },
      {
        id: 'header-contact',
        type: 'text',
        content: '📧 {{personal_info.email}} • 📱 {{personal_info.phone}} • 📍 {{personal_info.location}} • 💼 {{personal_info.linkedin}}',
        styles: {
          fontSize: '13px',
          color: '#555',
          marginBottom: '24px',
          paddingBottom: '12px',
          borderBottom: '2px solid #1a5490'
        }
      },
      {
        id: 'summary-heading',
        type: 'heading',
        content: 'PROFESSIONAL SUMMARY',
        styles: {
          fontSize: '14px',
          fontWeight: 'bold',
          color: '#1a5490',
          marginBottom: '8px',
          letterSpacing: '1px'
        }
      },
      {
        id: 'summary-content',
        type: 'text',
        content: '{{personal_info.summary}}',
        styles: {
          fontSize: '13px',
          lineHeight: '1.7',
          marginBottom: '24px'
        },
        metadata: { placeholder_key: 'personal_info.summary' }
      },
      {
        id: 'metrics-heading',
        type: 'heading',
        content: 'KEY METRICS & ACHIEVEMENTS',
        styles: {
          fontSize: '14px',
          fontWeight: 'bold',
          color: '#1a5490',
          marginBottom: '8px',
          letterSpacing: '1px'
        }
      },
      {
        id: 'metrics-content',
        type: 'list',
        content: [
          '📊 Improved operational efficiency by 35%',
          '💰 Identified $1.2M in cost savings',
          '📈 Increased data accuracy by 98%',
          '⚡ Reduced report generation time by 60%'
        ],
        styles: {
          fontSize: '13px',
          marginBottom: '24px',
          backgroundColor: '#f8f9fa',
          padding: '16px',
          borderRadius: '4px'
        }
      },
      {
        id: 'skills-heading',
        type: 'heading',
        content: 'TECHNICAL PROFICIENCIES',
        styles: {
          fontSize: '14px',
          fontWeight: 'bold',
          color: '#1a5490',
          marginBottom: '8px',
          letterSpacing: '1px'
        }
      },
      {
        id: 'skills-content',
        type: 'list',
        content: '{{skills.technical}}',
        styles: {
          fontSize: '13px',
          marginBottom: '24px'
        },
        metadata: { placeholder_key: 'skills.technical' }
      }
    ] as Block[]),
    globalStyles: JSON.stringify({
      fontFamily: "'Calibri', 'Segoe UI', sans-serif",
      primaryColor: '#1a5490',
      secondaryColor: '#666666',
      backgroundColor: '#ffffff',
      textColor: '#333333',
      headingColor: '#1a5490',
      pageMargins: '40px',
      sectionSpacing: '24px'
    }),
    previewImageUrl: '/templates/data-driven-professional.png'
  }
];

async function main() {
  console.log('🌱 Seeding resume templates...');

  // Clear existing templates
  await prisma.resumeTemplate.deleteMany({});
  console.log('🗑️  Cleared existing templates');

  // Create new templates
  for (const template of resumeTemplates) {
    await prisma.resumeTemplate.create({
      data: {
        ...template,
        isPublic: true,
        isActive: true,
        usageCount: 0
      }
    });
    console.log(`✅ Created template: ${template.name}`);
  }

  console.log(`🎉 Successfully seeded ${resumeTemplates.length} resume templates!`);
}

main()
  .then(async () => {
    await prisma.$disconnect();
  })
  .catch(async (e) => {
    console.error('❌ Error seeding templates:', e);
    await prisma.$disconnect();
    process.exit(1);
  });