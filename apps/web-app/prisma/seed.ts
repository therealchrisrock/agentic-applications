import { PrismaClient } from '@prisma/client';
import { faker } from '@faker-js/faker';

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

// Sample data generators
const generateUsers = (count: number) => {
  const users = [];
  for (let i = 0; i < count; i++) {
    const firstName = faker.person.firstName();
    const lastName = faker.person.lastName();
    const email = faker.internet.email({ firstName, lastName });
    
    users.push({
      id: faker.string.uuid(),
      name: `${firstName} ${lastName}`,
      email,
      emailVerified: faker.datatype.boolean(0.7) ? faker.date.recent({ days: 30 }) : null,
      image: faker.image.avatar(),
    });
  }
  return users;
};

const generateUserProfiles = (userIds: string[]) => {
  return userIds.map(userId => {
    const firstName = faker.person.firstName();
    const lastName = faker.person.lastName();
    const completionPercentage = faker.number.int({ min: 60, max: 100 });
    
    return {
      id: faker.string.uuid(),
      userId,
      fullName: `${firstName} ${lastName}`,
      email: faker.internet.email({ firstName, lastName }),
      phoneNumber: faker.phone.number(),
      location: `${faker.location.city()}, ${faker.location.state()}`,
      website: faker.internet.url(),
      linkedin: `https://linkedin.com/in/${firstName.toLowerCase()}-${lastName.toLowerCase()}`,
      github: `https://github.com/${firstName.toLowerCase()}${lastName.toLowerCase()}`,
      summary: faker.lorem.paragraphs(2, '\n\n'),
      completionPercentage,
      isCompleted: completionPercentage >= 90,
    };
  });
};

const generateEducation = (profileIds: string[]) => {
  const education = [];
  const institutions = [
    'Stanford University', 'MIT', 'Harvard University', 'UC Berkeley', 
    'Carnegie Mellon', 'University of Washington', 'Georgia Tech',
    'University of Michigan', 'Cornell University', 'Caltech'
  ];
  
  const degrees = [
    'Bachelor of Science', 'Master of Science', 'PhD', 'Bachelor of Arts',
    'Master of Business Administration', 'Master of Engineering'
  ];
  
  const fields = [
    'Computer Science', 'Software Engineering', 'Data Science', 'Business Administration',
    'Electrical Engineering', 'Mathematics', 'Physics', 'Economics', 'Psychology'
  ];

  profileIds.forEach(profileId => {
    const count = faker.number.int({ min: 1, max: 3 });
    for (let i = 0; i < count; i++) {
      const startDate = faker.date.between({ 
        from: new Date('2010-01-01'), 
        to: new Date('2020-01-01') 
      });
      const endDate = faker.date.between({ 
        from: startDate, 
        to: new Date('2024-01-01') 
      });
      const isCurrent = i === 0 && faker.datatype.boolean(0.1);
      
      education.push({
        id: faker.string.uuid(),
        profileId,
        institution: faker.helpers.arrayElement(institutions),
        degree: faker.helpers.arrayElement(degrees),
        fieldOfStudy: faker.helpers.arrayElement(fields),
        startDate,
        endDate: isCurrent ? null : endDate,
        isCurrent,
        description: faker.lorem.sentence({ min: 10, max: 20 }),
        gpa: faker.number.float({ min: 3.0, max: 4.0, fractionDigits: 2 }).toString(),
      });
    }
  });
  
  return education;
};

const generateWorkExperience = (profileIds: string[]) => {
  const experiences = [];
  const companies = [
    'Google', 'Microsoft', 'Amazon', 'Apple', 'Meta', 'Netflix', 'Tesla',
    'Uber', 'Airbnb', 'Stripe', 'Spotify', 'Slack', 'Zoom', 'Salesforce'
  ];
  
  const positions = [
    'Software Engineer', 'Senior Software Engineer', 'Staff Software Engineer',
    'Engineering Manager', 'Product Manager', 'Data Scientist', 
    'DevOps Engineer', 'Full Stack Developer', 'Tech Lead'
  ];

  profileIds.forEach(profileId => {
    const count = faker.number.int({ min: 2, max: 4 });
    let previousEndDate = new Date();
    
    for (let i = 0; i < count; i++) {
      const isCurrent = i === 0 && faker.datatype.boolean(0.3);
      const endDate = isCurrent ? null : previousEndDate;
      const startDate = faker.date.between({ 
        from: new Date(previousEndDate.getTime() - (3 * 365 * 24 * 60 * 60 * 1000)),
        to: previousEndDate 
      });
      
      const achievements = Array.from({ length: faker.number.int({ min: 2, max: 5 }) }, () => 
        faker.company.catchPhrase()
      );
      
      experiences.push({
        id: faker.string.uuid(),
        profileId,
        company: faker.helpers.arrayElement(companies),
        position: faker.helpers.arrayElement(positions),
        location: `${faker.location.city()}, ${faker.location.state()}`,
        startDate,
        endDate,
        isCurrent,
        description: faker.lorem.paragraphs(2),
        achievements: JSON.stringify(achievements),
      });
      
      previousEndDate = startDate;
    }
  });
  
  return experiences;
};

const generateSkills = (profileIds: string[]) => {
  const skills = [];
  const techSkills = [
    'JavaScript', 'TypeScript', 'Python', 'Java', 'Go', 'React', 'Node.js', 
    'PostgreSQL', 'MongoDB', 'AWS', 'Docker', 'Kubernetes'
  ];
  
  const softSkills = [
    'Leadership', 'Communication', 'Problem Solving', 'Team Collaboration',
    'Project Management', 'Strategic Thinking'
  ];
  
  const languages = ['English', 'Spanish', 'French', 'German', 'Mandarin'];
  const levels = ['beginner', 'intermediate', 'advanced', 'expert'];

  profileIds.forEach(profileId => {
    // Technical skills
    faker.helpers.arrayElements(techSkills, faker.number.int({ min: 6, max: 12 }))
      .forEach(skill => {
        skills.push({
          id: faker.string.uuid(),
          profileId,
          name: skill,
          category: 'technical',
          level: faker.helpers.arrayElement(levels),
        });
      });
    
    // Soft skills
    faker.helpers.arrayElements(softSkills, faker.number.int({ min: 3, max: 6 }))
      .forEach(skill => {
        skills.push({
          id: faker.string.uuid(),
          profileId,
          name: skill,
          category: 'soft',
          level: faker.helpers.arrayElement(['intermediate', 'advanced', 'expert']),
        });
      });
    
    // Languages
    faker.helpers.arrayElements(languages, faker.number.int({ min: 1, max: 3 }))
      .forEach(language => {
        skills.push({
          id: faker.string.uuid(),
          profileId,
          name: language,
          category: 'language',
          level: faker.helpers.arrayElement(levels),
        });
      });
  });
  
  return skills;
};

const generateCertifications = (profileIds: string[]) => {
  const certifications = [];
  const certs = [
    { name: 'AWS Certified Solutions Architect', issuer: 'Amazon Web Services' },
    { name: 'Google Cloud Professional Architect', issuer: 'Google Cloud' },
    { name: 'Microsoft Azure Expert', issuer: 'Microsoft' },
    { name: 'Certified Kubernetes Administrator', issuer: 'CNCF' },
    { name: 'PMP Project Management', issuer: 'PMI' }
  ];

  profileIds.forEach(profileId => {
    const count = faker.number.int({ min: 0, max: 3 });
    faker.helpers.arrayElements(certs, count).forEach(cert => {
      const issueDate = faker.date.between({ 
        from: new Date('2020-01-01'), 
        to: new Date() 
      });
      
      certifications.push({
        id: faker.string.uuid(),
        profileId,
        name: cert.name,
        issuer: cert.issuer,
        issueDate,
        expirationDate: faker.datatype.boolean(0.7) 
          ? faker.date.future({ years: 3, refDate: issueDate })
          : null,
        credentialId: faker.string.alphanumeric(10).toUpperCase(),
        credentialUrl: faker.internet.url(),
      });
    });
  });
  
  return certifications;
};

const generateGeneratedResumes = (userIds: string[], templateIds: string[]) => {
  const resumes = [];
  
  userIds.forEach(userId => {
    const count = faker.number.int({ min: 0, max: 3 });
    
    for (let i = 0; i < count; i++) {
      const templateId = faker.helpers.arrayElement(templateIds);
      const exportCount = faker.number.int({ min: 0, max: 10 });
      
      resumes.push({
        id: faker.string.uuid(),
        userId,
        templateId,
        title: `${faker.person.jobTitle()} Resume`,
        content: JSON.stringify({
          personalInfo: {
            fullName: faker.person.fullName(),
            email: faker.internet.email(),
            phone: faker.phone.number()
          },
          summary: faker.lorem.paragraph()
        }),
        metadata: JSON.stringify({
          targetJob: faker.person.jobTitle(),
          customizations: ['ATS optimized', 'keyword focused']
        }),
        isActive: faker.datatype.boolean(0.8),
        version: faker.number.int({ min: 1, max: 5 }),
        lastExportedAt: exportCount > 0 ? faker.date.recent({ days: 30 }) : null,
        exportCount,
      });
    }
  });
  
  return resumes;
};

async function main() {
  console.log('🌱 Starting comprehensive database seeding...');

  // Clear all existing data
  await prisma.generatedResume.deleteMany({});
  await prisma.resumeTemplate.deleteMany({});
  await prisma.certification.deleteMany({});
  await prisma.skill.deleteMany({});
  await prisma.workExperience.deleteMany({});
  await prisma.education.deleteMany({});
  await prisma.userProfile.deleteMany({});
  await prisma.session.deleteMany({});
  await prisma.account.deleteMany({});
  await prisma.verificationToken.deleteMany({});
  await prisma.user.deleteMany({});
  
  console.log('🗑️  Cleared existing data');

  // Create users
  const userData = generateUsers(15);
  const users = await Promise.all(
    userData.map(user => prisma.user.create({ data: user }))
  );
  const userIds = users.map(u => u.id);
  console.log(`✅ Created ${users.length} users`);

  // Create user profiles
  const profileData = generateUserProfiles(userIds);
  const profiles = await Promise.all(
    profileData.map(profile => prisma.userProfile.create({ data: profile }))
  );
  const profileIds = profiles.map(p => p.id);
  console.log(`✅ Created ${profiles.length} user profiles`);

  // Create education
  const educationData = generateEducation(profileIds);
  await Promise.all(
    educationData.map(education => prisma.education.create({ data: education }))
  );
  console.log(`✅ Created ${educationData.length} education records`);

  // Create work experience
  const experienceData = generateWorkExperience(profileIds);
  await Promise.all(
    experienceData.map(experience => prisma.workExperience.create({ data: experience }))
  );
  console.log(`✅ Created ${experienceData.length} work experiences`);

  // Create skills
  const skillsData = generateSkills(profileIds);
  await Promise.all(
    skillsData.map(skill => prisma.skill.create({ data: skill }))
  );
  console.log(`✅ Created ${skillsData.length} skills`);

  // Create certifications
  const certificationsData = generateCertifications(profileIds);
  await Promise.all(
    certificationsData.map(cert => prisma.certification.create({ data: cert }))
  );
  console.log(`✅ Created ${certificationsData.length} certifications`);

  // Create resume templates
  for (const template of templates) {
    await prisma.resumeTemplate.create({ data: template });
  }
  const allTemplates = await prisma.resumeTemplate.findMany();
  const templateIds = allTemplates.map(t => t.id);
  console.log(`✅ Created ${templates.length} resume templates`);

  // Create generated resumes
  const generatedResumesData = generateGeneratedResumes(userIds, templateIds);
  await Promise.all(
    generatedResumesData.map(resume => prisma.generatedResume.create({ data: resume }))
  );
  console.log(`✅ Created ${generatedResumesData.length} generated resumes`);


  // Create accounts and sessions for auth
  const accounts = userIds.flatMap(userId => {
    const providers = ['google', 'github'];
    return faker.helpers.arrayElements(providers, 1).map(provider => ({
      id: faker.string.uuid(),
      userId,
      type: 'oauth',
      provider,
      providerAccountId: faker.string.uuid(),
      access_token: faker.string.alphanumeric(64),
      expires_at: Math.floor(Date.now() / 1000) + 3600,
      token_type: 'Bearer',
    }));
  });
  
  await Promise.all(
    accounts.map(account => prisma.account.create({ data: account }))
  );
  console.log(`✅ Created ${accounts.length} accounts`);

  console.log('🎉 Database seeding completed successfully!');
  console.log(`
📊 Summary:
- ${users.length} users with profiles
- ${educationData.length} education records
- ${experienceData.length} work experiences
- ${skillsData.length} skills across categories
- ${certificationsData.length} certifications
- ${templates.length} resume templates
- ${generatedResumesData.length} generated resumes
- ${accounts.length} auth accounts
  `);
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