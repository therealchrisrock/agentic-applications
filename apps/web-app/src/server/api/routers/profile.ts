import { z } from "zod";
import {
  createTRPCRouter,
  protectedProcedure,
} from "~/server/api/trpc";

// Validation schemas
const personalInfoSchema = z.object({
  fullName: z.string().min(2, "Full name is required").optional(),
  email: z.string().email("Invalid email").optional(),
  phoneNumber: z.string().optional(),
  location: z.string().optional(),
  website: z.string().url("Invalid URL").optional().or(z.literal("")),
  linkedin: z.string().optional(),
  github: z.string().optional(),
  summary: z.string().optional(),
});

const educationSchema = z.object({
  id: z.string().optional(),
  institution: z.string().min(1, "Institution is required"),
  degree: z.string().optional(),
  fieldOfStudy: z.string().optional(),
  startDate: z.date().optional(),
  endDate: z.date().optional(),
  isCurrent: z.boolean().default(false),
  description: z.string().optional(),
  gpa: z.string().optional(),
});

const workExperienceSchema = z.object({
  id: z.string().optional(),
  company: z.string().min(1, "Company is required"),
  position: z.string().min(1, "Position is required"),
  location: z.string().optional(),
  startDate: z.date().optional(),
  endDate: z.date().optional(),
  isCurrent: z.boolean().default(false),
  description: z.string().optional(),
  achievements: z.string().optional(),
});

const skillSchema = z.object({
  id: z.string().optional(),
  name: z.string().min(1, "Skill name is required"),
  category: z.enum(["technical", "soft", "language"]),
  level: z.enum(["beginner", "intermediate", "advanced", "expert"]).optional(),
});

const certificationSchema = z.object({
  id: z.string().optional(),
  name: z.string().min(1, "Certification name is required"),
  issuer: z.string().min(1, "Issuer is required"),
  issueDate: z.date().optional(),
  expirationDate: z.date().optional(),
  credentialId: z.string().optional(),
  credentialUrl: z.string().url("Invalid URL").optional().or(z.literal("")),
});

const calculateCompletionPercentage = (profile: any): number => {
  let totalFields = 0;
  let filledFields = 0;

  // Personal info fields (8 fields, weight: 40%)
  const personalFields = ['fullName', 'email', 'phoneNumber', 'location', 'website', 'linkedin', 'github', 'summary'];
  personalFields.forEach(field => {
    totalFields += 5; // Weight personal fields more heavily
    if (profile[field] && profile[field].trim() !== '') {
      filledFields += 5;
    }
  });

  // Education (weight: 20%)
  totalFields += 20;
  if (profile.education && profile.education.length > 0) {
    filledFields += 20;
  }

  // Work experience (weight: 20%)
  totalFields += 20;
  if (profile.workExperience && profile.workExperience.length > 0) {
    filledFields += 20;
  }

  // Skills (weight: 15%)
  totalFields += 15;
  if (profile.skills && profile.skills.length > 0) {
    filledFields += 15;
  }

  // Certifications (weight: 5%)
  totalFields += 5;
  if (profile.certifications && profile.certifications.length > 0) {
    filledFields += 5;
  }

  return Math.round((filledFields / totalFields) * 100);
};

export const profileRouter = createTRPCRouter({
  // Get user's profile
  get: protectedProcedure.query(async ({ ctx }) => {
    const profile = await ctx.db.userProfile.findUnique({
      where: { userId: ctx.session.user.id },
      include: {
        education: {
          orderBy: { startDate: "desc" },
        },
        workExperience: {
          orderBy: { startDate: "desc" },
        },
        skills: {
          orderBy: { category: "asc" },
        },
        certifications: {
          orderBy: { issueDate: "desc" },
        },
      },
    });

    return profile;
  }),

  // Create initial profile
  create: protectedProcedure
    .input(personalInfoSchema)
    .mutation(async ({ ctx, input }) => {
      const existingProfile = await ctx.db.userProfile.findUnique({
        where: { userId: ctx.session.user.id },
      });

      if (existingProfile) {
        throw new Error("Profile already exists");
      }

      const completionPercentage = calculateCompletionPercentage(input);

      const profile = await ctx.db.userProfile.create({
        data: {
          userId: ctx.session.user.id,
          ...input,
          completionPercentage,
          isCompleted: completionPercentage >= 80,
        },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      return profile;
    }),

  // Update personal information
  updatePersonalInfo: protectedProcedure
    .input(personalInfoSchema)
    .mutation(async ({ ctx, input }) => {
      const profile = await ctx.db.userProfile.findUnique({
        where: { userId: ctx.session.user.id },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      if (!profile) {
        throw new Error("Profile not found");
      }

      const updatedData = { ...profile, ...input };
      const completionPercentage = calculateCompletionPercentage(updatedData);

      const updatedProfile = await ctx.db.userProfile.update({
        where: { userId: ctx.session.user.id },
        data: {
          ...input,
          completionPercentage,
          isCompleted: completionPercentage >= 80,
        },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      return updatedProfile;
    }),

  // Add education
  addEducation: protectedProcedure
    .input(educationSchema)
    .mutation(async ({ ctx, input }) => {
      const profile = await ctx.db.userProfile.findUnique({
        where: { userId: ctx.session.user.id },
      });

      if (!profile) {
        throw new Error("Profile not found");
      }

      const education = await ctx.db.education.create({
        data: {
          profileId: profile.id,
          ...input,
        },
      });

      // Update profile completion percentage
      const updatedProfile = await ctx.db.userProfile.findUnique({
        where: { id: profile.id },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      if (updatedProfile) {
        const completionPercentage = calculateCompletionPercentage(updatedProfile);
        await ctx.db.userProfile.update({
          where: { id: profile.id },
          data: {
            completionPercentage,
            isCompleted: completionPercentage >= 80,
          },
        });
      }

      return education;
    }),

  // Update education
  updateEducation: protectedProcedure
    .input(educationSchema.extend({ id: z.string() }))
    .mutation(async ({ ctx, input }) => {
      const { id, ...data } = input;

      const education = await ctx.db.education.update({
        where: { id },
        data,
      });

      // Update profile completion percentage
      const profile = await ctx.db.userProfile.findUnique({
        where: { userId: ctx.session.user.id },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      if (profile) {
        const completionPercentage = calculateCompletionPercentage(profile);
        await ctx.db.userProfile.update({
          where: { id: profile.id },
          data: {
            completionPercentage,
            isCompleted: completionPercentage >= 80,
          },
        });
      }

      return education;
    }),

  // Delete education
  deleteEducation: protectedProcedure
    .input(z.object({ id: z.string() }))
    .mutation(async ({ ctx, input }) => {
      await ctx.db.education.delete({
        where: { id: input.id },
      });

      // Update profile completion percentage
      const profile = await ctx.db.userProfile.findUnique({
        where: { userId: ctx.session.user.id },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      if (profile) {
        const completionPercentage = calculateCompletionPercentage(profile);
        await ctx.db.userProfile.update({
          where: { id: profile.id },
          data: {
            completionPercentage,
            isCompleted: completionPercentage >= 80,
          },
        });
      }

      return { success: true };
    }),

  // Add work experience
  addWorkExperience: protectedProcedure
    .input(workExperienceSchema)
    .mutation(async ({ ctx, input }) => {
      const profile = await ctx.db.userProfile.findUnique({
        where: { userId: ctx.session.user.id },
      });

      if (!profile) {
        throw new Error("Profile not found");
      }

      const workExperience = await ctx.db.workExperience.create({
        data: {
          profileId: profile.id,
          ...input,
        },
      });

      // Update profile completion percentage
      const updatedProfile = await ctx.db.userProfile.findUnique({
        where: { id: profile.id },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      if (updatedProfile) {
        const completionPercentage = calculateCompletionPercentage(updatedProfile);
        await ctx.db.userProfile.update({
          where: { id: profile.id },
          data: {
            completionPercentage,
            isCompleted: completionPercentage >= 80,
          },
        });
      }

      return workExperience;
    }),

  // Update work experience
  updateWorkExperience: protectedProcedure
    .input(workExperienceSchema.extend({ id: z.string() }))
    .mutation(async ({ ctx, input }) => {
      const { id, ...data } = input;

      const workExperience = await ctx.db.workExperience.update({
        where: { id },
        data,
      });

      // Update profile completion percentage
      const profile = await ctx.db.userProfile.findUnique({
        where: { userId: ctx.session.user.id },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      if (profile) {
        const completionPercentage = calculateCompletionPercentage(profile);
        await ctx.db.userProfile.update({
          where: { id: profile.id },
          data: {
            completionPercentage,
            isCompleted: completionPercentage >= 80,
          },
        });
      }

      return workExperience;
    }),

  // Delete work experience
  deleteWorkExperience: protectedProcedure
    .input(z.object({ id: z.string() }))
    .mutation(async ({ ctx, input }) => {
      await ctx.db.workExperience.delete({
        where: { id: input.id },
      });

      // Update profile completion percentage
      const profile = await ctx.db.userProfile.findUnique({
        where: { userId: ctx.session.user.id },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      if (profile) {
        const completionPercentage = calculateCompletionPercentage(profile);
        await ctx.db.userProfile.update({
          where: { id: profile.id },
          data: {
            completionPercentage,
            isCompleted: completionPercentage >= 80,
          },
        });
      }

      return { success: true };
    }),

  // Add skill
  addSkill: protectedProcedure
    .input(skillSchema)
    .mutation(async ({ ctx, input }) => {
      const profile = await ctx.db.userProfile.findUnique({
        where: { userId: ctx.session.user.id },
      });

      if (!profile) {
        throw new Error("Profile not found");
      }

      const skill = await ctx.db.skill.create({
        data: {
          profileId: profile.id,
          ...input,
        },
      });

      // Update profile completion percentage
      const updatedProfile = await ctx.db.userProfile.findUnique({
        where: { id: profile.id },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      if (updatedProfile) {
        const completionPercentage = calculateCompletionPercentage(updatedProfile);
        await ctx.db.userProfile.update({
          where: { id: profile.id },
          data: {
            completionPercentage,
            isCompleted: completionPercentage >= 80,
          },
        });
      }

      return skill;
    }),

  // Update skill
  updateSkill: protectedProcedure
    .input(skillSchema.extend({ id: z.string() }))
    .mutation(async ({ ctx, input }) => {
      const { id, ...data } = input;

      const skill = await ctx.db.skill.update({
        where: { id },
        data,
      });

      // Update profile completion percentage
      const profile = await ctx.db.userProfile.findUnique({
        where: { userId: ctx.session.user.id },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      if (profile) {
        const completionPercentage = calculateCompletionPercentage(profile);
        await ctx.db.userProfile.update({
          where: { id: profile.id },
          data: {
            completionPercentage,
            isCompleted: completionPercentage >= 80,
          },
        });
      }

      return skill;
    }),

  // Delete skill
  deleteSkill: protectedProcedure
    .input(z.object({ id: z.string() }))
    .mutation(async ({ ctx, input }) => {
      await ctx.db.skill.delete({
        where: { id: input.id },
      });

      // Update profile completion percentage
      const profile = await ctx.db.userProfile.findUnique({
        where: { userId: ctx.session.user.id },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      if (profile) {
        const completionPercentage = calculateCompletionPercentage(profile);
        await ctx.db.userProfile.update({
          where: { id: profile.id },
          data: {
            completionPercentage,
            isCompleted: completionPercentage >= 80,
          },
        });
      }

      return { success: true };
    }),

  // Add certification
  addCertification: protectedProcedure
    .input(certificationSchema)
    .mutation(async ({ ctx, input }) => {
      const profile = await ctx.db.userProfile.findUnique({
        where: { userId: ctx.session.user.id },
      });

      if (!profile) {
        throw new Error("Profile not found");
      }

      const certification = await ctx.db.certification.create({
        data: {
          profileId: profile.id,
          ...input,
        },
      });

      // Update profile completion percentage
      const updatedProfile = await ctx.db.userProfile.findUnique({
        where: { id: profile.id },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      if (updatedProfile) {
        const completionPercentage = calculateCompletionPercentage(updatedProfile);
        await ctx.db.userProfile.update({
          where: { id: profile.id },
          data: {
            completionPercentage,
            isCompleted: completionPercentage >= 80,
          },
        });
      }

      return certification;
    }),

  // Update certification
  updateCertification: protectedProcedure
    .input(certificationSchema.extend({ id: z.string() }))
    .mutation(async ({ ctx, input }) => {
      const { id, ...data } = input;

      const certification = await ctx.db.certification.update({
        where: { id },
        data,
      });

      // Update profile completion percentage
      const profile = await ctx.db.userProfile.findUnique({
        where: { userId: ctx.session.user.id },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      if (profile) {
        const completionPercentage = calculateCompletionPercentage(profile);
        await ctx.db.userProfile.update({
          where: { id: profile.id },
          data: {
            completionPercentage,
            isCompleted: completionPercentage >= 80,
          },
        });
      }

      return certification;
    }),

  // Delete certification
  deleteCertification: protectedProcedure
    .input(z.object({ id: z.string() }))
    .mutation(async ({ ctx, input }) => {
      await ctx.db.certification.delete({
        where: { id: input.id },
      });

      // Update profile completion percentage
      const profile = await ctx.db.userProfile.findUnique({
        where: { userId: ctx.session.user.id },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      if (profile) {
        const completionPercentage = calculateCompletionPercentage(profile);
        await ctx.db.userProfile.update({
          where: { id: profile.id },
          data: {
            completionPercentage,
            isCompleted: completionPercentage >= 80,
          },
        });
      }

      return { success: true };
    }),

  // Bulk populate profile from OCR data
  populateFromOCR: protectedProcedure
    .input(z.object({
      personalInfo: z.object({
        fullName: z.string().nullable(),
        email: z.string().nullable(),
        phoneNumber: z.string().nullable(),
        location: z.string().nullable(),
        website: z.string().nullable(),
        linkedin: z.string().nullable(),
        github: z.string().nullable(),
        summary: z.string().nullable(),
      }),
      workExperience: z.array(z.object({
        company: z.string(),
        position: z.string(),
        location: z.string().nullable(),
        startDate: z.string().nullable().transform((val) => val ? new Date(val) : null),
        endDate: z.string().nullable().transform((val) => val ? new Date(val) : null),
        isCurrent: z.boolean(),
        description: z.string().nullable(),
        achievements: z.string().nullable(),
      })),
      education: z.array(z.object({
        institution: z.string(),
        degree: z.string().nullable(),
        fieldOfStudy: z.string().nullable(),
        startDate: z.string().nullable().transform((val) => val ? new Date(val) : null),
        endDate: z.string().nullable().transform((val) => val ? new Date(val) : null),
        isCurrent: z.boolean(),
        description: z.string().nullable(),
        gpa: z.string().nullable(),
      })),
      skills: z.array(z.object({
        name: z.string(),
        category: z.enum(["technical", "soft", "language"]),
        level: z.enum(["beginner", "intermediate", "advanced", "expert"]).nullable(),
      })),
      certifications: z.array(z.object({
        name: z.string(),
        issuer: z.string(),
        issueDate: z.string().nullable().transform((val) => val ? new Date(val) : null),
        expirationDate: z.string().nullable().transform((val) => val ? new Date(val) : null),
        credentialId: z.string().nullable(),
        credentialUrl: z.string().nullable(),
      })),
      // Optional resume file metadata (when user chooses to save resume)
      originalResume: z.object({
        url: z.string(),
        filename: z.string(),
        size: z.number(),
        type: z.string(),
        uploadedAt: z.date(),
      }).optional(),
    }))
    .mutation(async ({ ctx, input }) => {
      // Check if profile exists
      let profile = await ctx.db.userProfile.findUnique({
        where: { userId: ctx.session.user.id },
        include: {
          education: true,
          workExperience: true,
          skills: true,
          certifications: true,
        },
      });

      // Create profile if it doesn't exist
      if (!profile) {
        profile = await ctx.db.userProfile.create({
          data: {
            userId: ctx.session.user.id,
            completionPercentage: 0,
            isCompleted: false,
          },
          include: {
            education: true,
            workExperience: true,
            skills: true,
            certifications: true,
          },
        });
      }

      // Update personal information and resume file metadata if provided
      const personalData = Object.fromEntries(
        Object.entries(input.personalInfo).filter(([_, value]) => value !== null)
      );

      const updateData: any = personalData;

      // Add resume file metadata if provided
      if (input.originalResume) {
        updateData.originalResumeUrl = input.originalResume.url;
        updateData.originalResumeFilename = input.originalResume.filename;
        updateData.originalResumeSize = input.originalResume.size;
        updateData.originalResumeType = input.originalResume.type;
        updateData.resumeUploadedAt = input.originalResume.uploadedAt;
      }

      await ctx.db.userProfile.update({
        where: { id: profile.id },
        data: updateData,
      });

      // Add work experience
      for (const work of input.workExperience) {
        await ctx.db.workExperience.create({
          data: {
            profileId: profile.id,
            ...work,
          },
        });
      }

      // Add education
      for (const edu of input.education) {
        await ctx.db.education.create({
          data: {
            profileId: profile.id,
            ...edu,
          },
        });
      }

      // Add skills
      for (const skill of input.skills) {
        await ctx.db.skill.create({
          data: {
            profileId: profile.id,
            ...skill,
          },
        });
      }

      // Add certifications
      for (const cert of input.certifications) {
        await ctx.db.certification.create({
          data: {
            profileId: profile.id,
            ...cert,
          },
        });
      }

      // Get updated profile with all relations
      const updatedProfile = await ctx.db.userProfile.findUnique({
        where: { id: profile.id },
        include: {
          education: {
            orderBy: { startDate: "desc" },
          },
          workExperience: {
            orderBy: { startDate: "desc" },
          },
          skills: {
            orderBy: { category: "asc" },
          },
          certifications: {
            orderBy: { issueDate: "desc" },
          },
        },
      });

      // Update completion percentage
      if (updatedProfile) {
        const completionPercentage = calculateCompletionPercentage(updatedProfile);
        await ctx.db.userProfile.update({
          where: { id: profile.id },
          data: {
            completionPercentage,
            isCompleted: completionPercentage >= 80,
          },
        });

        return {
          ...updatedProfile,
          completionPercentage,
          isCompleted: completionPercentage >= 80,
        };
      }

      return updatedProfile;
    }),

  // Get saved resumes for the user
  getSavedResumes: protectedProcedure.query(async ({ ctx }) => {
    const profile = await ctx.db.userProfile.findUnique({
      where: { userId: ctx.session.user.id },
      select: {
        originalResumeUrl: true,
        originalResumeFilename: true,
        originalResumeSize: true,
        originalResumeType: true,
        resumeUploadedAt: true,
      },
    });

    // Return the saved resume info if it exists
    if (profile?.originalResumeUrl) {
      return [{
        url: profile.originalResumeUrl,
        filename: profile.originalResumeFilename,
        size: profile.originalResumeSize,
        type: profile.originalResumeType,
        uploadedAt: profile.resumeUploadedAt,
      }];
    }

    return [];
  }),
});