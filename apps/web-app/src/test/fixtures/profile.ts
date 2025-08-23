/**
 * Test fixtures for profile testing
 */

import { type ProfileSetupData } from '../../app/profile/types';

export const emptyProfileData: ProfileSetupData = {
  personalInfo: {
    fullName: '',
    email: '',
    phoneNumber: '',
    location: '',
    website: '',
    linkedin: '',
    github: '',
    summary: '',
  },
  education: [],
  workExperience: [],
  skills: [],
  certifications: [],
};

export const minimalProfileData: ProfileSetupData = {
  personalInfo: {
    fullName: 'John Doe',
    email: 'john@example.com',
    phoneNumber: '',
    location: '',
    website: '',
    linkedin: '',
    github: '',
    summary: '',
  },
  education: [],
  workExperience: [],
  skills: [],
  certifications: [],
};

export const completeProfileData: ProfileSetupData = {
  personalInfo: {
    fullName: 'John Doe',
    email: 'john.doe@example.com',
    phoneNumber: '+1-555-0123',
    location: 'San Francisco, CA',
    website: 'https://johndoe.com',
    linkedin: 'https://linkedin.com/in/johndoe',
    github: 'https://github.com/johndoe',
    summary: 'Experienced software engineer with 5+ years in full-stack development, specializing in React, Node.js, and cloud architecture. Passionate about building scalable web applications and mentoring junior developers.',
  },
  education: [
    {
      id: '1',
      institution: 'Stanford University',
      degree: 'Bachelor of Science',
      fieldOfStudy: 'Computer Science',
      startDate: '2018-09',
      endDate: '2022-06',
      isCurrent: false,
      description: 'Focused on algorithms, data structures, and software engineering principles. Completed coursework in machine learning, distributed systems, and human-computer interaction.',
      gpa: '3.8',
    },
    {
      id: '2',
      institution: 'Stanford University',
      degree: 'Master of Science',
      fieldOfStudy: 'Computer Science',
      startDate: '2022-09',
      endDate: '2024-06',
      isCurrent: false,
      description: 'Specialized in distributed systems and software architecture. Completed thesis on microservices performance optimization.',
      gpa: '3.9',
    },
  ],
  workExperience: [
    {
      id: '1',
      company: 'Google',
      position: 'Software Engineer',
      location: 'Mountain View, CA',
      startDate: '2022-07',
      endDate: '',
      isCurrent: true,
      description: 'Developing and maintaining search algorithms for web search. Working with large-scale distributed systems and machine learning models.',
      achievements: 'Improved search result relevance by 15% through algorithm optimization. Led a team of 3 engineers in redesigning the query processing pipeline.',
    },
    {
      id: '2',
      company: 'Microsoft',
      position: 'Software Engineering Intern',
      location: 'Redmond, WA',
      startDate: '2021-06',
      endDate: '2021-09',
      isCurrent: false,
      description: 'Worked on Azure cloud services, focusing on containerization and orchestration systems.',
      achievements: 'Implemented automated deployment pipeline that reduced deployment time by 40%. Contributed to open-source Kubernetes tooling.',
    },
  ],
  skills: [
    {
      id: '1',
      name: 'Python',
      category: 'technical',
      level: 'expert',
    },
    {
      id: '2',
      name: 'TypeScript',
      category: 'technical',
      level: 'advanced',
    },
    {
      id: '3',
      name: 'React',
      category: 'technical',
      level: 'expert',
    },
    {
      id: '4',
      name: 'Node.js',
      category: 'technical',
      level: 'advanced',
    },
    {
      id: '5',
      name: 'AWS',
      category: 'technical',
      level: 'intermediate',
    },
    {
      id: '6',
      name: 'Leadership',
      category: 'soft',
      level: 'intermediate',
    },
    {
      id: '7',
      name: 'Spanish',
      category: 'language',
      level: 'intermediate',
    },
  ],
  certifications: [
    {
      id: '1',
      name: 'AWS Solutions Architect - Associate',
      issuer: 'Amazon Web Services',
      issueDate: '2023-03',
      expirationDate: '2026-03',
      credentialId: 'AWS-SAA-12345',
      credentialUrl: 'https://aws.amazon.com/verification/aws-saa-12345',
    },
    {
      id: '2',
      name: 'Professional Scrum Master I',
      issuer: 'Scrum.org',
      issueDate: '2022-11',
      expirationDate: '',
      credentialId: 'PSM-67890',
      credentialUrl: 'https://scrum.org/certificates/psm-67890',
    },
  ],
};

export const partialProfileData: ProfileSetupData = {
  personalInfo: {
    fullName: 'Jane Smith',
    email: 'jane.smith@example.com',
    phoneNumber: '+1-555-9999',
    location: 'New York, NY',
    website: '',
    linkedin: 'https://linkedin.com/in/janesmith',
    github: '',
    summary: 'Frontend developer with a passion for user experience.',
  },
  education: [
    {
      id: '1',
      institution: 'NYU',
      degree: 'Bachelor of Arts',
      fieldOfStudy: 'Design',
      startDate: '2019-09',
      endDate: '2023-05',
      isCurrent: false,
      description: 'Focused on interaction design and visual communication.',
      gpa: '',
    },
  ],
  workExperience: [
    {
      id: '1',
      company: 'Startup Inc',
      position: 'Frontend Developer',
      location: 'Remote',
      startDate: '2023-06',
      endDate: '',
      isCurrent: true,
      description: 'Building responsive web applications using React and TypeScript.',
      achievements: '',
    },
  ],
  skills: [
    {
      id: '1',
      name: 'React',
      category: 'technical',
      level: 'advanced',
    },
    {
      id: '2',
      name: 'CSS',
      category: 'technical',
      level: 'expert',
    },
  ],
  certifications: [],
};

// Mock API responses
export const mockProfileResponse = {
  id: 'profile-123',
  userId: 'user-123',
  fullName: 'John Doe',
  email: 'john@example.com',
  phoneNumber: '+1-555-0123',
  location: 'San Francisco, CA',
  website: 'https://johndoe.com',
  linkedin: 'https://linkedin.com/in/johndoe',
  github: 'https://github.com/johndoe',
  summary: 'Experienced software engineer',
  completionPercentage: 85,
  isCompleted: true,
  createdAt: new Date('2024-01-01'),
  updatedAt: new Date('2024-01-15'),
  education: [
    {
      id: 'edu-1',
      institution: 'Stanford University',
      degree: 'Bachelor of Science',
      fieldOfStudy: 'Computer Science',
      startDate: new Date('2018-09-01'),
      endDate: new Date('2022-06-15'),
      isCurrent: false,
      description: 'Focused on algorithms and software engineering',
      gpa: '3.8',
    },
  ],
  workExperience: [
    {
      id: 'work-1',
      company: 'Google',
      position: 'Software Engineer',
      location: 'Mountain View, CA',
      startDate: new Date('2022-07-01'),
      endDate: null,
      isCurrent: true,
      description: 'Developing search algorithms',
      achievements: 'Improved search relevance by 15%',
    },
  ],
  skills: [
    {
      id: 'skill-1',
      name: 'Python',
      category: 'technical' as const,
      level: 'expert' as const,
    },
    {
      id: 'skill-2',
      name: 'Leadership',
      category: 'soft' as const,
      level: 'intermediate' as const,
    },
  ],
  certifications: [
    {
      id: 'cert-1',
      name: 'AWS Solutions Architect',
      issuer: 'Amazon Web Services',
      issueDate: new Date('2023-03-15'),
      expirationDate: new Date('2026-03-15'),
      credentialId: 'AWS-SAA-12345',
      credentialUrl: 'https://aws.amazon.com/verification',
    },
  ],
};

// Test utilities
export const createMockProfile = (overrides: Partial<typeof mockProfileResponse> = {}) => ({
  ...mockProfileResponse,
  ...overrides,
});

export const createMockProfileData = (overrides: Partial<ProfileSetupData> = {}): ProfileSetupData => ({
  ...emptyProfileData,
  ...overrides,
  personalInfo: {
    ...emptyProfileData.personalInfo,
    ...overrides.personalInfo,
  },
});