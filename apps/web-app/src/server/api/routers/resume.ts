import { z } from "zod";
import { createTRPCRouter, protectedProcedure } from "~/server/api/trpc";

// Zod schemas for resume data
const ResumeContentSchema = z.object({
  personalInfo: z.object({
    fullName: z.string(),
    email: z.string(),
    phoneNumber: z.string().optional(),
    location: z.string().optional(),
    website: z.string().optional(),
    linkedin: z.string().optional(),
    github: z.string().optional(),
    summary: z.string().optional(),
  }),
  workExperience: z.array(z.object({
    company: z.string(),
    position: z.string(),
    location: z.string().optional(),
    startDate: z.date().optional(),
    endDate: z.date().optional(),
    isCurrent: z.boolean().default(false),
    description: z.string().optional(),
    achievements: z.array(z.string()).optional(),
  })),
  education: z.array(z.object({
    institution: z.string(),
    degree: z.string().optional(),
    fieldOfStudy: z.string().optional(),
    startDate: z.date().optional(),
    endDate: z.date().optional(),
    isCurrent: z.boolean().default(false),
    description: z.string().optional(),
    gpa: z.string().optional(),
  })),
  skills: z.array(z.object({
    name: z.string(),
    category: z.string(),
    level: z.string().optional(),
  })),
  certifications: z.array(z.object({
    name: z.string(),
    issuer: z.string(),
    issueDate: z.date().optional(),
    expirationDate: z.date().optional(),
    credentialId: z.string().optional(),
    credentialUrl: z.string().optional(),
  })),
});

const ResumeMetadataSchema = z.object({
  jobDescription: z.string().optional(),
  targetIndustry: z.string().optional(),
  experienceLevel: z.string().optional(),
  customizations: z.record(z.any()).optional(),
  generatedAt: z.date(),
  aiEnhanced: z.boolean().default(false),
});

export const resumeRouter = createTRPCRouter({
  // Generate a new resume
  generate: protectedProcedure
    .input(z.object({
      templateId: z.string(),
      title: z.string(),
      jobDescription: z.string().optional(),
      targetIndustry: z.string().optional(),
      experienceLevel: z.enum(['entry', 'mid', 'senior', 'executive']).optional(),
      customizations: z.record(z.any()).optional(),
      useProfileSections: z.object({
        personalInfo: z.boolean().default(true),
        workExperience: z.boolean().default(true),
        education: z.boolean().default(true),
        skills: z.boolean().default(true),
        certifications: z.boolean().default(true),
      }).optional(),
    }))
    .mutation(async ({ ctx, input }) => {
      const { templateId, title, jobDescription, targetIndustry, experienceLevel, customizations, useProfileSections } = input;
      const userId = ctx.session.user.id;

      // Get user profile data
      const userProfile = await ctx.db.userProfile.findUnique({
        where: { userId },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      if (!userProfile) {
        throw new Error("User profile not found. Please complete your profile first.");
      }

      // Get template data
      const template = await ctx.db.resumeTemplate.findUnique({
        where: { id: templateId, isActive: true },
      });

      if (!template) {
        throw new Error("Template not found");
      }

      // Build resume content from profile data
      const resumeContent = {
        personalInfo: {
          fullName: userProfile.fullName ?? "",
          email: userProfile.email ?? "",
          phoneNumber: userProfile.phoneNumber,
          location: userProfile.location,
          website: userProfile.website,
          linkedin: userProfile.linkedin,
          github: userProfile.github,
          summary: userProfile.summary,
        },
        workExperience: useProfileSections?.workExperience !== false ? userProfile.workExperience.map(exp => ({
          company: exp.company,
          position: exp.position,
          location: exp.location,
          startDate: exp.startDate,
          endDate: exp.endDate,
          isCurrent: exp.isCurrent,
          description: exp.description,
          achievements: exp.achievements ? JSON.parse(exp.achievements) : [],
        })) : [],
        education: useProfileSections?.education !== false ? userProfile.education.map(edu => ({
          institution: edu.institution,
          degree: edu.degree,
          fieldOfStudy: edu.fieldOfStudy,
          startDate: edu.startDate,
          endDate: edu.endDate,
          isCurrent: edu.isCurrent,
          description: edu.description,
          gpa: edu.gpa,
        })) : [],
        skills: useProfileSections?.skills !== false ? userProfile.skills.map(skill => ({
          name: skill.name,
          category: skill.category,
          level: skill.level,
        })) : [],
        certifications: useProfileSections?.certifications !== false ? userProfile.certifications.map(cert => ({
          name: cert.name,
          issuer: cert.issuer,
          issueDate: cert.issueDate,
          expirationDate: cert.expirationDate,
          credentialId: cert.credentialId,
          credentialUrl: cert.credentialUrl,
        })) : [],
      };

      // Create metadata
      const metadata = {
        jobDescription,
        targetIndustry,
        experienceLevel,
        customizations,
        generatedAt: new Date(),
        aiEnhanced: !!jobDescription, // Mark as AI enhanced if job description provided
      };

      // Create the resume record
      const resume = await ctx.db.generatedResume.create({
        data: {
          userId,
          templateId,
          title,
          content: JSON.stringify(resumeContent),
          metadata: JSON.stringify(metadata),
          isActive: true,
          version: 1,
        },
        include: {
          template: true,
        },
      });

      // Increment template usage count
      await ctx.db.resumeTemplate.update({
        where: { id: templateId },
        data: {
          usageCount: { increment: 1 },
          updatedAt: new Date(),
        },
      });

      return {
        id: resume.id,
        title: resume.title,
        templateId: resume.templateId,
        templateName: resume.template.name,
        createdAt: resume.createdAt,
        content: JSON.parse(resume.content),
        metadata: JSON.parse(resume.metadata ?? '{}'),
      };
    }),

  // Get user's resumes
  list: protectedProcedure
    .input(z.object({
      limit: z.number().min(1).max(50).default(20),
      offset: z.number().min(0).default(0),
      search: z.string().optional(),
      templateId: z.string().optional(),
    }))
    .query(async ({ ctx, input }) => {
      const { limit, offset, search, templateId } = input;
      const userId = ctx.session.user.id;

      const where: any = {
        userId,
        isActive: true,
      };

      if (templateId) {
        where.templateId = templateId;
      }

      if (search) {
        where.title = {
          contains: search,
          mode: 'insensitive',
        };
      }

      const resumes = await ctx.db.generatedResume.findMany({
        where,
        orderBy: [
          { updatedAt: 'desc' },
          { createdAt: 'desc' },
        ],
        take: limit,
        skip: offset,
        include: {
          template: {
            select: {
              id: true,
              name: true,
              category: true,
              previewImageUrl: true,
            },
          },
        },
      });

      const total = await ctx.db.generatedResume.count({ where });

      return {
        resumes: resumes.map(resume => ({
          id: resume.id,
          title: resume.title,
          templateId: resume.templateId,
          template: resume.template,
          isActive: resume.isActive,
          version: resume.version,
          lastExportedAt: resume.lastExportedAt,
          exportCount: resume.exportCount,
          createdAt: resume.createdAt,
          updatedAt: resume.updatedAt,
          metadata: resume.metadata ? JSON.parse(resume.metadata) : {},
        })),
        total,
        hasMore: offset + limit < total,
      };
    }),

  // Get resume by ID
  getById: protectedProcedure
    .input(z.object({ id: z.string() }))
    .query(async ({ ctx, input }) => {
      const userId = ctx.session.user.id;
      
      const resume = await ctx.db.generatedResume.findFirst({
        where: {
          id: input.id,
          userId,
          isActive: true,
        },
        include: {
          template: true,
        },
      });

      if (!resume) {
        throw new Error("Resume not found");
      }

      return {
        id: resume.id,
        userId: resume.userId,
        templateId: resume.templateId,
        template: {
          ...resume.template,
          blocks: JSON.parse(resume.template.blocks),
          globalStyles: JSON.parse(resume.template.globalStyles),
        },
        title: resume.title,
        content: JSON.parse(resume.content),
        metadata: resume.metadata ? JSON.parse(resume.metadata) : {},
        isActive: resume.isActive,
        version: resume.version,
        lastExportedAt: resume.lastExportedAt,
        exportCount: resume.exportCount,
        createdAt: resume.createdAt,
        updatedAt: resume.updatedAt,
      };
    }),

  // Update resume
  update: protectedProcedure
    .input(z.object({
      id: z.string(),
      title: z.string().optional(),
      content: ResumeContentSchema.optional(),
      metadata: ResumeMetadataSchema.optional(),
    }))
    .mutation(async ({ ctx, input }) => {
      const userId = ctx.session.user.id;
      const { id, title, content, metadata } = input;

      // Verify ownership
      const existingResume = await ctx.db.generatedResume.findFirst({
        where: {
          id,
          userId,
          isActive: true,
        },
      });

      if (!existingResume) {
        throw new Error("Resume not found or access denied");
      }

      const updateData: any = {
        updatedAt: new Date(),
      };

      if (title) {
        updateData.title = title;
      }

      if (content) {
        updateData.content = JSON.stringify(content);
      }

      if (metadata) {
        const existingMetadata = existingResume.metadata ? JSON.parse(existingResume.metadata) : {};
        updateData.metadata = JSON.stringify({ ...existingMetadata, ...metadata });
      }

      const updatedResume = await ctx.db.generatedResume.update({
        where: { id },
        data: updateData,
        include: {
          template: true,
        },
      });

      return {
        id: updatedResume.id,
        title: updatedResume.title,
        content: JSON.parse(updatedResume.content),
        metadata: updatedResume.metadata ? JSON.parse(updatedResume.metadata) : {},
        updatedAt: updatedResume.updatedAt,
      };
    }),

  // Delete resume
  delete: protectedProcedure
    .input(z.object({ id: z.string() }))
    .mutation(async ({ ctx, input }) => {
      const userId = ctx.session.user.id;

      // Verify ownership and soft delete
      const deletedResume = await ctx.db.generatedResume.updateMany({
        where: {
          id: input.id,
          userId,
          isActive: true,
        },
        data: {
          isActive: false,
          updatedAt: new Date(),
        },
      });

      if (deletedResume.count === 0) {
        throw new Error("Resume not found or access denied");
      }

      return { success: true };
    }),

  // Get resume statistics
  getStats: protectedProcedure
    .query(async ({ ctx }) => {
      const userId = ctx.session.user.id;

      const [totalCount, recentCount] = await Promise.all([
        ctx.db.generatedResume.count({
          where: { userId, isActive: true },
        }),
        ctx.db.generatedResume.count({
          where: {
            userId,
            isActive: true,
            createdAt: {
              gte: new Date(Date.now() - 30 * 24 * 60 * 60 * 1000), // Last 30 days
            },
          },
        }),
      ]);

      const templateUsage = await ctx.db.generatedResume.groupBy({
        by: ['templateId'],
        where: { userId, isActive: true },
        _count: {
          templateId: true,
        },
        take: 5,
        orderBy: {
          _count: {
            templateId: 'desc',
          },
        },
      });

      const templates = await ctx.db.resumeTemplate.findMany({
        where: {
          id: { in: templateUsage.map(t => t.templateId) },
        },
        select: {
          id: true,
          name: true,
          category: true,
        },
      });

      const topTemplates = templateUsage.map(usage => {
        const template = templates.find(t => t.id === usage.templateId);
        return {
          templateId: usage.templateId,
          templateName: template?.name ?? 'Unknown',
          templateCategory: template?.category ?? 'unknown',
          count: usage._count.templateId,
        };
      });

      return {
        totalResumes: totalCount,
        recentResumes: recentCount,
        topTemplates,
      };
    }),

  // Duplicate resume
  duplicate: protectedProcedure
    .input(z.object({
      id: z.string(),
      title: z.string(),
    }))
    .mutation(async ({ ctx, input }) => {
      const userId = ctx.session.user.id;

      const originalResume = await ctx.db.generatedResume.findFirst({
        where: {
          id: input.id,
          userId,
          isActive: true,
        },
      });

      if (!originalResume) {
        throw new Error("Resume not found or access denied");
      }

      const duplicatedResume = await ctx.db.generatedResume.create({
        data: {
          userId,
          templateId: originalResume.templateId,
          title: input.title,
          content: originalResume.content,
          metadata: originalResume.metadata,
          isActive: true,
          version: 1,
        },
        include: {
          template: true,
        },
      });

      return {
        id: duplicatedResume.id,
        title: duplicatedResume.title,
        templateId: duplicatedResume.templateId,
        templateName: duplicatedResume.template.name,
        createdAt: duplicatedResume.createdAt,
      };
    }),

  // Track export
  trackExport: protectedProcedure
    .input(z.object({
      id: z.string(),
      format: z.enum(['pdf', 'docx', 'html', 'json']),
    }))
    .mutation(async ({ ctx, input }) => {
      const userId = ctx.session.user.id;

      const updatedResume = await ctx.db.generatedResume.updateMany({
        where: {
          id: input.id,
          userId,
          isActive: true,
        },
        data: {
          exportCount: { increment: 1 },
          lastExportedAt: new Date(),
          updatedAt: new Date(),
        },
      });

      if (updatedResume.count === 0) {
        throw new Error("Resume not found or access denied");
      }

      return { success: true };
    }),

  // Auto-save for Lexical editor changes (debounced)
  autoSave: protectedProcedure
    .input(z.object({
      id: z.string(),
      editorState: z.string(), // Serialized Lexical editor state
      title: z.string().optional(),
    }))
    .mutation(async ({ ctx, input }) => {
      const userId = ctx.session.user.id;
      const { id, editorState, title } = input;

      // Verify ownership
      const existingResume = await ctx.db.generatedResume.findFirst({
        where: {
          id,
          userId,
          isActive: true,
        },
      });

      if (!existingResume) {
        throw new Error("Resume not found or access denied");
      }

      const updateData: any = {
        updatedAt: new Date(),
      };

      // Update editor state in content field as lexicalState
      const currentContent = existingResume.content ? JSON.parse(existingResume.content) : {};
      updateData.content = JSON.stringify({
        ...currentContent,
        lexicalState: editorState,
      });

      if (title) {
        updateData.title = title;
      }

      const updatedResume = await ctx.db.generatedResume.update({
        where: { id },
        data: updateData,
      });

      return {
        success: true,
        updatedAt: updatedResume.updatedAt,
      };
    }),
});