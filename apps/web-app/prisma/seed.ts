import { PrismaClient } from '@prisma/client';

const prisma = new PrismaClient();

// Define block types and interfaces
interface Block {
  id: string;
  type: 'text' | 'heading' | 'list' | 'column' | 'separator';
  content: string | string[] | Block[];
  styles: BlockStyles;
  metadata?: Record<string, any>;
}

interface BlockStyles {
  fontSize?: string;
  fontWeight?: string;
  color?: string;
  backgroundColor?: string;
  padding?: string;
  margin?: string;
  textAlign?: 'left' | 'center' | 'right';
  lineHeight?: string;
}

interface GlobalStyles {
  fontFamily: string;
  primaryColor: string;
  secondaryColor: string;
  backgroundColor: string;
  textColor: string;
  headingColor: string;
  pageMargins: string;
  sectionSpacing: string;
}

// Template data
const templates = [
  {
    name: 'Modern Professional',
    description: 'Clean, modern design perfect for tech and business professionals',
    category: 'tech',
    blocks: JSON.stringify([
      {
        id: 'header',
        type: 'column',
        content: [
          {
            id: 'personal-info',
            type: 'text',
            content: '{{personal_info.full_name}}',
            styles: { fontSize: '28px', fontWeight: 'bold', textAlign: 'left' }
          },
          {
            id: 'contact-info',
            type: 'text',
            content: '{{personal_info.email}} | {{personal_info.phone}} | {{personal_info.location}}',
            styles: { fontSize: '14px', color: '#666', textAlign: 'right' }
          }
        ],
        styles: { padding: '20px 0', backgroundColor: '#f8f9fa' }
      },
      {
        id: 'summary',
        type: 'heading',
        content: 'Professional Summary',
        styles: { fontSize: '18px', fontWeight: 'bold', color: '#2c3e50', margin: '20px 0 10px' }
      },
      {
        id: 'summary-content',
        type: 'text',
        content: '{{personal_info.summary}}',
        styles: { fontSize: '14px', lineHeight: '1.6' }
      },
      {
        id: 'experience',
        type: 'heading',
        content: 'Work Experience',
        styles: { fontSize: '18px', fontWeight: 'bold', color: '#2c3e50', margin: '20px 0 10px' }
      },
      {
        id: 'experience-list',
        type: 'list',
        content: '{{work_experience}}',
        styles: { fontSize: '14px', lineHeight: '1.6' }
      },
      {
        id: 'education',
        type: 'heading',
        content: 'Education',
        styles: { fontSize: '18px', fontWeight: 'bold', color: '#2c3e50', margin: '20px 0 10px' }
      },
      {
        id: 'education-list',
        type: 'list',
        content: '{{education}}',
        styles: { fontSize: '14px', lineHeight: '1.6' }
      },
      {
        id: 'skills',
        type: 'heading',
        content: 'Skills',
        styles: { fontSize: '18px', fontWeight: 'bold', color: '#2c3e50', margin: '20px 0 10px' }
      },
      {
        id: 'skills-content',
        type: 'text',
        content: '{{skills.technical}}',
        styles: { fontSize: '14px', lineHeight: '1.6' }
      }
    ] as Block[]),
    globalStyles: JSON.stringify({
      fontFamily: 'Inter, sans-serif',
      primaryColor: '#2c3e50',
      secondaryColor: '#3498db',
      backgroundColor: '#ffffff',
      textColor: '#333333',
      headingColor: '#2c3e50',
      pageMargins: '40px',
      sectionSpacing: '20px'
    } as GlobalStyles),
    previewImageUrl: '/template-modern-professional.png'
  },
  {
    name: 'Executive Classic',
    description: 'Traditional, elegant design for senior-level positions',
    category: 'business',
    blocks: JSON.stringify([
      {
        id: 'header',
        type: 'text',
        content: '{{personal_info.full_name}}',
        styles: { fontSize: '32px', fontWeight: 'bold', textAlign: 'center', color: '#1a365d' }
      },
      {
        id: 'contact',
        type: 'text',
        content: '{{personal_info.email}} | {{personal_info.phone}} | {{personal_info.location}}',
        styles: { fontSize: '12px', textAlign: 'center', color: '#666', margin: '10px 0' }
      },
      {
        id: 'separator',
        type: 'separator',
        content: '',
        styles: { backgroundColor: '#1a365d', margin: '20px 0' }
      },
      {
        id: 'summary',
        type: 'heading',
        content: 'EXECUTIVE SUMMARY',
        styles: { fontSize: '16px', fontWeight: 'bold', color: '#1a365d', margin: '25px 0 10px', textAlign: 'center' }
      },
      {
        id: 'summary-content',
        type: 'text',
        content: '{{personal_info.summary}}',
        styles: { fontSize: '13px', lineHeight: '1.7', textAlign: 'justify' }
      },
      {
        id: 'experience',
        type: 'heading',
        content: 'PROFESSIONAL EXPERIENCE',
        styles: { fontSize: '16px', fontWeight: 'bold', color: '#1a365d', margin: '25px 0 10px', textAlign: 'center' }
      },
      {
        id: 'experience-list',
        type: 'list',
        content: '{{work_experience}}',
        styles: { fontSize: '13px', lineHeight: '1.7' }
      }
    ] as Block[]),
    globalStyles: JSON.stringify({
      fontFamily: 'Times New Roman, serif',
      primaryColor: '#1a365d',
      secondaryColor: '#2d3748',
      backgroundColor: '#ffffff',
      textColor: '#333333',
      headingColor: '#1a365d',
      pageMargins: '50px',
      sectionSpacing: '25px'
    } as GlobalStyles),
    previewImageUrl: '/template-executive-classic.png'
  },
  {
    name: 'Creative Portfolio',
    description: 'Vibrant, creative design for designers and creative professionals',
    category: 'creative',
    blocks: JSON.stringify([
      {
        id: 'header',
        type: 'column',
        content: [
          {
            id: 'name',
            type: 'text',
            content: '{{personal_info.full_name}}',
            styles: { fontSize: '36px', fontWeight: 'bold', color: '#e91e63' }
          },
          {
            id: 'title',
            type: 'text',
            content: 'Creative Professional',
            styles: { fontSize: '18px', color: '#9c27b0', fontWeight: '300' }
          }
        ],
        styles: { backgroundColor: '#f3e5f5', padding: '30px', margin: '0 0 20px' }
      },
      {
        id: 'contact-section',
        type: 'column',
        content: [
          {
            id: 'contact-left',
            type: 'text',
            content: '{{personal_info.email}} | {{personal_info.phone}}',
            styles: { fontSize: '14px', color: '#666' }
          },
          {
            id: 'contact-right',
            type: 'text',
            content: '{{personal_info.website}} | {{personal_info.linkedin}}',
            styles: { fontSize: '14px', color: '#666', textAlign: 'right' }
          }
        ],
        styles: { margin: '0 0 30px' }
      },
      {
        id: 'about',
        type: 'heading',
        content: 'About Me',
        styles: { fontSize: '24px', fontWeight: 'bold', color: '#e91e63', margin: '20px 0 15px' }
      },
      {
        id: 'about-content',
        type: 'text',
        content: '{{personal_info.summary}}',
        styles: { fontSize: '14px', lineHeight: '1.8' }
      }
    ] as Block[]),
    globalStyles: JSON.stringify({
      fontFamily: 'Poppins, sans-serif',
      primaryColor: '#e91e63',
      secondaryColor: '#9c27b0',
      backgroundColor: '#ffffff',
      textColor: '#333333',
      headingColor: '#e91e63',
      pageMargins: '30px',
      sectionSpacing: '25px'
    } as GlobalStyles),
    previewImageUrl: '/template-creative-portfolio.png'
  },
  {
    name: 'Academic Scholar',
    description: 'Professional academic template for researchers and educators',
    category: 'academic',
    blocks: JSON.stringify([
      {
        id: 'header',
        type: 'text',
        content: '{{personal_info.full_name}}, Ph.D.',
        styles: { fontSize: '26px', fontWeight: 'bold', textAlign: 'center', color: '#2c5530' }
      },
      {
        id: 'affiliation',
        type: 'text',
        content: 'Academic Professional',
        styles: { fontSize: '14px', textAlign: 'center', color: '#666', margin: '5px 0 15px' }
      },
      {
        id: 'contact',
        type: 'text',
        content: '{{personal_info.email}} | {{personal_info.phone}} | {{personal_info.location}}',
        styles: { fontSize: '12px', textAlign: 'center', color: '#666' }
      },
      {
        id: 'research-interests',
        type: 'heading',
        content: 'Research Interests',
        styles: { fontSize: '16px', fontWeight: 'bold', color: '#2c5530', margin: '25px 0 10px' }
      },
      {
        id: 'research-content',
        type: 'text',
        content: '{{personal_info.summary}}',
        styles: { fontSize: '13px', lineHeight: '1.6' }
      },
      {
        id: 'education',
        type: 'heading',
        content: 'Education',
        styles: { fontSize: '16px', fontWeight: 'bold', color: '#2c5530', margin: '20px 0 10px' }
      },
      {
        id: 'education-list',
        type: 'list',
        content: '{{education}}',
        styles: { fontSize: '13px', lineHeight: '1.6' }
      },
      {
        id: 'experience',
        type: 'heading',
        content: 'Academic Experience',
        styles: { fontSize: '16px', fontWeight: 'bold', color: '#2c5530', margin: '20px 0 10px' }
      },
      {
        id: 'experience-list',
        type: 'list',
        content: '{{work_experience}}',
        styles: { fontSize: '13px', lineHeight: '1.6' }
      }
    ] as Block[]),
    globalStyles: JSON.stringify({
      fontFamily: 'Crimson Text, serif',
      primaryColor: '#2c5530',
      secondaryColor: '#4a7c59',
      backgroundColor: '#ffffff',
      textColor: '#333333',
      headingColor: '#2c5530',
      pageMargins: '45px',
      sectionSpacing: '20px'
    } as GlobalStyles),
    previewImageUrl: '/template-academic-scholar.png'
  },
  {
    name: 'Tech Specialist',
    description: 'Technical resume optimized for software engineers and developers',
    category: 'tech',
    blocks: JSON.stringify([
      {
        id: 'header',
        type: 'column',
        content: [
          {
            id: 'name',
            type: 'text',
            content: '{{personal_info.full_name}}',
            styles: { fontSize: '30px', fontWeight: 'bold', color: '#0066cc' }
          },
          {
            id: 'contact',
            type: 'text',
            content: '{{personal_info.email}} | {{personal_info.github}} | {{personal_info.linkedin}}',
            styles: { fontSize: '14px', color: '#666', textAlign: 'right' }
          }
        ],
        styles: { padding: '25px 0', borderBottom: '3px solid #0066cc' }
      },
      {
        id: 'tech-summary',
        type: 'heading',
        content: 'Technical Summary',
        styles: { fontSize: '18px', fontWeight: 'bold', color: '#0066cc', margin: '20px 0 10px' }
      },
      {
        id: 'tech-summary-content',
        type: 'text',
        content: '{{personal_info.summary}}',
        styles: { fontSize: '14px', lineHeight: '1.6' }
      },
      {
        id: 'technical-skills',
        type: 'heading',
        content: 'Technical Skills',
        styles: { fontSize: '18px', fontWeight: 'bold', color: '#0066cc', margin: '20px 0 10px' }
      },
      {
        id: 'skills-content',
        type: 'text',
        content: '{{skills.technical}}',
        styles: { fontSize: '14px', lineHeight: '1.6' }
      },
      {
        id: 'experience',
        type: 'heading',
        content: 'Professional Experience',
        styles: { fontSize: '18px', fontWeight: 'bold', color: '#0066cc', margin: '20px 0 10px' }
      },
      {
        id: 'experience-list',
        type: 'list',
        content: '{{work_experience}}',
        styles: { fontSize: '14px', lineHeight: '1.6' }
      }
    ] as Block[]),
    globalStyles: JSON.stringify({
      fontFamily: 'Roboto Mono, monospace',
      primaryColor: '#0066cc',
      secondaryColor: '#4d94ff',
      backgroundColor: '#ffffff',
      textColor: '#333333',
      headingColor: '#0066cc',
      pageMargins: '35px',
      sectionSpacing: '18px'
    } as GlobalStyles),
    previewImageUrl: '/template-tech-specialist.png'
  },
  {
    name: 'Minimalist Clean',
    description: 'Ultra-clean, minimalist design focusing on content',
    category: 'business',
    blocks: JSON.stringify([
      {
        id: 'header',
        type: 'text',
        content: '{{personal_info.full_name}}',
        styles: { fontSize: '28px', fontWeight: '300', textAlign: 'left', color: '#333' }
      },
      {
        id: 'contact',
        type: 'text',
        content: '{{personal_info.email}} • {{personal_info.phone}} • {{personal_info.location}}',
        styles: { fontSize: '14px', color: '#666', margin: '10px 0 40px' }
      },
      {
        id: 'summary',
        type: 'text',
        content: '{{personal_info.summary}}',
        styles: { fontSize: '15px', lineHeight: '1.7', margin: '0 0 40px' }
      },
      {
        id: 'experience',
        type: 'heading',
        content: 'Experience',
        styles: { fontSize: '16px', fontWeight: '600', color: '#333', margin: '0 0 20px' }
      },
      {
        id: 'experience-list',
        type: 'list',
        content: '{{work_experience}}',
        styles: { fontSize: '14px', lineHeight: '1.6', margin: '0 0 40px' }
      },
      {
        id: 'education',
        type: 'heading',
        content: 'Education',
        styles: { fontSize: '16px', fontWeight: '600', color: '#333', margin: '0 0 20px' }
      },
      {
        id: 'education-list',
        type: 'list',
        content: '{{education}}',
        styles: { fontSize: '14px', lineHeight: '1.6' }
      }
    ] as Block[]),
    globalStyles: JSON.stringify({
      fontFamily: 'Source Sans Pro, sans-serif',
      primaryColor: '#333333',
      secondaryColor: '#666666',
      backgroundColor: '#ffffff',
      textColor: '#333333',
      headingColor: '#333333',
      pageMargins: '60px',
      sectionSpacing: '30px'
    } as GlobalStyles),
    previewImageUrl: '/template-minimalist-clean.png'
  }
];

async function main() {
  console.log('🌱 Starting template seeding...');

  // Clear existing templates
  await prisma.resumeTemplate.deleteMany({});
  console.log('✅ Cleared existing templates');

  // Create new templates
  for (const template of templates) {
    await prisma.resumeTemplate.create({
      data: template,
    });
    console.log(`✅ Created template: ${template.name}`);
  }

  console.log(`🎉 Successfully seeded ${templates.length} resume templates!`);
}

main()
  .then(async () => {
    await prisma.$disconnect();
  })
  .catch(async (e) => {
    console.error('❌ Seeding failed:', e);
    await prisma.$disconnect();
    process.exit(1);
  });