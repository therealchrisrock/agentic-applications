/**
 * Test database utilities
 */

import { PrismaClient } from '@prisma/client';

let testDb: PrismaClient;

export const getTestDb = () => {
  if (!testDb) {
    testDb = new PrismaClient({
      datasources: {
        db: {
          url: process.env.TEST_DATABASE_URL || 'file:./test.db',
        },
      },
    });
  }
  return testDb;
};

export const cleanupTestDb = async () => {
  const db = getTestDb();
  
  // Clean up in reverse order due to foreign key constraints
  await db.certification.deleteMany();
  await db.skill.deleteMany();
  await db.workExperience.deleteMany();
  await db.education.deleteMany();
  await db.userProfile.deleteMany();
  await db.post.deleteMany();
  await db.account.deleteMany();
  await db.session.deleteMany();
  await db.verificationToken.deleteMany();
  await db.user.deleteMany();
};

export const disconnectTestDb = async () => {
  if (testDb) {
    await testDb.$disconnect();
  }
};

export const createTestUser = async (overrides: Partial<{
  id: string;
  name: string;
  email: string;
}> = {}) => {
  const db = getTestDb();
  
  const userData = {
    id: 'test-user-123',
    name: 'Test User',
    email: 'test@example.com',
    ...overrides,
  };
  
  return await db.user.create({
    data: userData,
  });
};

export const createTestProfile = async (userId: string, overrides: any = {}) => {
  const db = getTestDb();
  
  const profileData = {
    userId,
    fullName: 'Test User',
    email: 'test@example.com',
    completionPercentage: 25,
    isCompleted: false,
    ...overrides,
  };
  
  return await db.userProfile.create({
    data: profileData,
  });
};

export const createTestEducation = async (profileId: string, overrides: any = {}) => {
  const db = getTestDb();
  
  const educationData = {
    profileId,
    institution: 'Test University',
    degree: 'Test Degree',
    ...overrides,
  };
  
  return await db.education.create({
    data: educationData,
  });
};

export const createTestWorkExperience = async (profileId: string, overrides: any = {}) => {
  const db = getTestDb();
  
  const workData = {
    profileId,
    company: 'Test Company',
    position: 'Test Position',
    ...overrides,
  };
  
  return await db.workExperience.create({
    data: workData,
  });
};

export const createTestSkill = async (profileId: string, overrides: any = {}) => {
  const db = getTestDb();
  
  const skillData = {
    profileId,
    name: 'Test Skill',
    category: 'technical',
    ...overrides,
  };
  
  return await db.skill.create({
    data: skillData,
  });
};

export const createTestCertification = async (profileId: string, overrides: any = {}) => {
  const db = getTestDb();
  
  const certData = {
    profileId,
    name: 'Test Certification',
    issuer: 'Test Issuer',
    ...overrides,
  };
  
  return await db.certification.create({
    data: certData,
  });
};