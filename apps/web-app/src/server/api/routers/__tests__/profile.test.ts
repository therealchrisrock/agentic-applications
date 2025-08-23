/**
 * Integration tests for profile tRPC router
 */

import { describe, it, expect, beforeEach, afterEach } from 'vitest';
import { type Session } from 'next-auth';
import { type PrismaClient } from '@prisma/client';
import { appRouter } from '~/server/api/root';
import { createTRPCMsw } from 'msw-trpc';
import { db } from '~/server/db';

// Mock session for testing
const mockSession: Session = {
  user: {
    id: 'test-user-id',
    name: 'Test User',
    email: 'test@example.com',
  },
  expires: '2024-12-31',
};

// Create test context
const createTestContext = () => ({
  db,
  session: mockSession,
});

describe('Profile tRPC Router', () => {
  let testUserId: string;
  let testProfileId: string;

  beforeEach(async () => {
    testUserId = mockSession.user.id;
    
    // Clean up any existing test data
    await db.userProfile.deleteMany({
      where: { userId: testUserId }
    });
    
    await db.user.deleteMany({
      where: { id: testUserId }
    });

    // Create test user
    await db.user.create({
      data: {
        id: testUserId,
        name: mockSession.user.name,
        email: mockSession.user.email,
      }
    });
  });

  afterEach(async () => {
    // Clean up test data
    await db.userProfile.deleteMany({
      where: { userId: testUserId }
    });
    
    await db.user.deleteMany({
      where: { id: testUserId }
    });
  });

  describe('profile.get', () => {
    it('should return null when profile does not exist', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      const result = await caller.profile.get();
      
      expect(result).toBeNull();
    });

    it('should return profile when it exists', async () => {
      // Create a profile first
      await db.userProfile.create({
        data: {
          userId: testUserId,
          fullName: 'John Doe',
          email: 'john@example.com',
          completionPercentage: 25,
          isCompleted: false,
        }
      });

      const caller = appRouter.createCaller(createTestContext());
      
      const result = await caller.profile.get();
      
      expect(result).not.toBeNull();
      expect(result?.fullName).toBe('John Doe');
      expect(result?.email).toBe('john@example.com');
      expect(result?.completionPercentage).toBe(25);
      expect(result?.isCompleted).toBe(false);
    });

    it('should return profile with related data', async () => {
      // Create profile with related data
      const profile = await db.userProfile.create({
        data: {
          userId: testUserId,
          fullName: 'John Doe',
          email: 'john@example.com',
          completionPercentage: 80,
          isCompleted: true,
        }
      });

      // Add education
      await db.education.create({
        data: {
          profileId: profile.id,
          institution: 'Stanford University',
          degree: 'Bachelor of Science',
          fieldOfStudy: 'Computer Science',
        }
      });

      // Add work experience
      await db.workExperience.create({
        data: {
          profileId: profile.id,
          company: 'Google',
          position: 'Software Engineer',
        }
      });

      // Add skill
      await db.skill.create({
        data: {
          profileId: profile.id,
          name: 'Python',
          category: 'technical',
          level: 'advanced',
        }
      });

      // Add certification
      await db.certification.create({
        data: {
          profileId: profile.id,
          name: 'AWS Solutions Architect',
          issuer: 'Amazon Web Services',
        }
      });

      const caller = appRouter.createCaller(createTestContext());
      
      const result = await caller.profile.get();
      
      expect(result).not.toBeNull();
      expect(result?.education).toHaveLength(1);
      expect(result?.workExperience).toHaveLength(1);
      expect(result?.skills).toHaveLength(1);
      expect(result?.certifications).toHaveLength(1);
      
      expect(result?.education[0]?.institution).toBe('Stanford University');
      expect(result?.workExperience[0]?.company).toBe('Google');
      expect(result?.skills[0]?.name).toBe('Python');
      expect(result?.certifications[0]?.name).toBe('AWS Solutions Architect');
    });
  });

  describe('profile.create', () => {
    it('should create a new profile successfully', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      const input = {
        fullName: 'John Doe',
        email: 'john@example.com',
        phoneNumber: '+1-555-0123',
        location: 'San Francisco, CA',
        summary: 'Experienced software engineer',
      };

      const result = await caller.profile.create(input);
      
      expect(result).not.toBeNull();
      expect(result.fullName).toBe('John Doe');
      expect(result.email).toBe('john@example.com');
      expect(result.phoneNumber).toBe('+1-555-0123');
      expect(result.completionPercentage).toBeGreaterThan(0);
      
      // Verify it was saved to database
      const savedProfile = await db.userProfile.findUnique({
        where: { userId: testUserId }
      });
      
      expect(savedProfile).not.toBeNull();
      expect(savedProfile?.fullName).toBe('John Doe');
    });

    it('should throw error if profile already exists', async () => {
      // Create existing profile
      await db.userProfile.create({
        data: {
          userId: testUserId,
          fullName: 'Existing User',
          completionPercentage: 25,
          isCompleted: false,
        }
      });

      const caller = appRouter.createCaller(createTestContext());
      
      const input = {
        fullName: 'John Doe',
        email: 'john@example.com',
      };

      await expect(caller.profile.create(input)).rejects.toThrow('Profile already exists');
    });

    it('should calculate completion percentage correctly', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      const input = {
        fullName: 'John Doe',
        email: 'john@example.com',
        phoneNumber: '+1-555-0123',
        location: 'San Francisco, CA',
        website: 'https://johndoe.com',
        linkedin: 'https://linkedin.com/in/johndoe',
        github: 'https://github.com/johndoe',
        summary: 'Experienced software engineer with 5 years of experience',
      };

      const result = await caller.profile.create(input);
      
      // With comprehensive personal info, should have higher completion percentage
      expect(result.completionPercentage).toBeGreaterThan(30);
      
      // But without education, work, skills, should not be completed
      expect(result.isCompleted).toBe(false);
    });
  });

  describe('profile.updatePersonalInfo', () => {
    beforeEach(async () => {
      // Create initial profile
      await db.userProfile.create({
        data: {
          userId: testUserId,
          fullName: 'John Doe',
          completionPercentage: 25,
          isCompleted: false,
        }
      });
    });

    it('should update personal info successfully', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      const input = {
        fullName: 'John Smith',
        email: 'john.smith@example.com',
        phoneNumber: '+1-555-9999',
      };

      const result = await caller.profile.updatePersonalInfo(input);
      
      expect(result.fullName).toBe('John Smith');
      expect(result.email).toBe('john.smith@example.com');
      expect(result.phoneNumber).toBe('+1-555-9999');
    });

    it('should update completion percentage after update', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      // Get initial completion
      const initialProfile = await caller.profile.get();
      const initialCompletion = initialProfile?.completionPercentage ?? 0;
      
      const input = {
        fullName: 'John Smith',
        email: 'john.smith@example.com',
        phoneNumber: '+1-555-9999',
        location: 'New York, NY',
        website: 'https://johnsmith.com',
        summary: 'Senior software engineer',
      };

      const result = await caller.profile.updatePersonalInfo(input);
      
      expect(result.completionPercentage).toBeGreaterThan(initialCompletion);
    });
  });

  describe('profile.addEducation', () => {
    beforeEach(async () => {
      await db.userProfile.create({
        data: {
          userId: testUserId,
          fullName: 'John Doe',
          completionPercentage: 25,
          isCompleted: false,
        }
      });
    });

    it('should add education successfully', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      const input = {
        institution: 'Stanford University',
        degree: 'Bachelor of Science',
        fieldOfStudy: 'Computer Science',
        startDate: new Date('2018-09-01'),
        endDate: new Date('2022-06-15'),
        isCurrent: false,
        gpa: '3.8',
      };

      const result = await caller.profile.addEducation(input);
      
      expect(result.education).toHaveLength(1);
      expect(result.education[0]?.institution).toBe('Stanford University');
      expect(result.education[0]?.degree).toBe('Bachelor of Science');
      expect(result.education[0]?.gpa).toBe('3.8');
    });

    it('should increase completion percentage after adding education', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      const initialProfile = await caller.profile.get();
      const initialCompletion = initialProfile?.completionPercentage ?? 0;
      
      const input = {
        institution: 'Stanford University',
        degree: 'Bachelor of Science',
        fieldOfStudy: 'Computer Science',
      };

      const result = await caller.profile.addEducation(input);
      
      expect(result.completionPercentage).toBeGreaterThan(initialCompletion);
    });
  });

  describe('profile.addWorkExperience', () => {
    beforeEach(async () => {
      await db.userProfile.create({
        data: {
          userId: testUserId,
          fullName: 'John Doe',
          completionPercentage: 25,
          isCompleted: false,
        }
      });
    });

    it('should add work experience successfully', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      const input = {
        company: 'Google',
        position: 'Software Engineer',
        location: 'Mountain View, CA',
        startDate: new Date('2022-07-01'),
        isCurrent: true,
        description: 'Working on search algorithms',
      };

      const result = await caller.profile.addWorkExperience(input);
      
      expect(result.workExperience).toHaveLength(1);
      expect(result.workExperience[0]?.company).toBe('Google');
      expect(result.workExperience[0]?.position).toBe('Software Engineer');
      expect(result.workExperience[0]?.isCurrent).toBe(true);
    });
  });

  describe('profile.addSkill', () => {
    beforeEach(async () => {
      await db.userProfile.create({
        data: {
          userId: testUserId,
          fullName: 'John Doe',
          completionPercentage: 25,
          isCompleted: false,
        }
      });
    });

    it('should add skill successfully', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      const input = {
        name: 'Python',
        category: 'technical' as const,
        level: 'advanced' as const,
      };

      const result = await caller.profile.addSkill(input);
      
      expect(result.skills).toHaveLength(1);
      expect(result.skills[0]?.name).toBe('Python');
      expect(result.skills[0]?.category).toBe('technical');
      expect(result.skills[0]?.level).toBe('advanced');
    });

    it('should validate skill category', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      const input = {
        name: 'Python',
        category: 'invalid' as any,
      };

      await expect(caller.profile.addSkill(input)).rejects.toThrow();
    });
  });

  describe('profile.addCertification', () => {
    beforeEach(async () => {
      await db.userProfile.create({
        data: {
          userId: testUserId,
          fullName: 'John Doe',
          completionPercentage: 25,
          isCompleted: false,
        }
      });
    });

    it('should add certification successfully', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      const input = {
        name: 'AWS Solutions Architect',
        issuer: 'Amazon Web Services',
        issueDate: new Date('2023-01-15'),
        expirationDate: new Date('2026-01-15'),
        credentialId: 'AWS-123456',
      };

      const result = await caller.profile.addCertification(input);
      
      expect(result.certifications).toHaveLength(1);
      expect(result.certifications[0]?.name).toBe('AWS Solutions Architect');
      expect(result.certifications[0]?.issuer).toBe('Amazon Web Services');
      expect(result.certifications[0]?.credentialId).toBe('AWS-123456');
    });
  });

  describe('profile completion logic', () => {
    it('should mark profile as completed when reaching 80% completion', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      // Create comprehensive profile
      await caller.profile.create({
        fullName: 'John Doe',
        email: 'john@example.com',
        phoneNumber: '+1-555-0123',
        location: 'San Francisco, CA',
        website: 'https://johndoe.com',
        linkedin: 'https://linkedin.com/in/johndoe',
        github: 'https://github.com/johndoe',
        summary: 'Experienced software engineer with 5+ years',
      });

      // Add education
      await caller.profile.addEducation({
        institution: 'Stanford University',
        degree: 'Bachelor of Science',
        fieldOfStudy: 'Computer Science',
      });

      // Add work experience
      await caller.profile.addWorkExperience({
        company: 'Google',
        position: 'Software Engineer',
        isCurrent: true,
      });

      // Add skills
      await caller.profile.addSkill({
        name: 'Python',
        category: 'technical',
        level: 'advanced',
      });

      const result = await caller.profile.get();
      
      // Should be completed with comprehensive data
      expect(result?.completionPercentage).toBeGreaterThanOrEqual(80);
      expect(result?.isCompleted).toBe(true);
    });
  });

  describe('validation', () => {
    beforeEach(async () => {
      await db.userProfile.create({
        data: {
          userId: testUserId,
          fullName: 'John Doe',
          completionPercentage: 25,
          isCompleted: false,
        }
      });
    });

    it('should validate required fields for education', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      const input = {
        institution: '', // Required field empty
        degree: 'Bachelor of Science',
      };

      await expect(caller.profile.addEducation(input)).rejects.toThrow();
    });

    it('should validate required fields for work experience', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      const input = {
        company: '', // Required field empty
        position: 'Engineer',
      };

      await expect(caller.profile.addWorkExperience(input)).rejects.toThrow();
    });

    it('should validate skill name is required', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      const input = {
        name: '', // Required field empty
        category: 'technical' as const,
      };

      await expect(caller.profile.addSkill(input)).rejects.toThrow();
    });

    it('should validate URL format for website', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      const input = {
        fullName: 'John Doe',
        website: 'not-a-url', // Invalid URL
      };

      await expect(caller.profile.updatePersonalInfo(input)).rejects.toThrow();
    });

    it('should validate email format', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      const input = {
        fullName: 'John Doe',
        email: 'not-an-email', // Invalid email
      };

      await expect(caller.profile.updatePersonalInfo(input)).rejects.toThrow();
    });
  });

  describe('error handling', () => {
    it('should handle profile not found gracefully', async () => {
      const caller = appRouter.createCaller(createTestContext());
      
      // Try to update when no profile exists
      const input = {
        fullName: 'John Doe',
      };

      await expect(caller.profile.updatePersonalInfo(input)).rejects.toThrow('Profile not found');
    });
  });
});