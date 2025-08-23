import { z } from "zod";
import {
  createTRPCRouter,
  protectedProcedure,
} from "~/server/api/trpc";

export const dashboardRouter = createTRPCRouter({
  // Get dashboard analytics data
  getAnalytics: protectedProcedure.query(async ({ ctx }) => {
    const userId = ctx.session.user.id;

    // Get user profile with completion data
    const profile = await ctx.db.userProfile.findUnique({
      where: { userId },
      include: {
        education: true,
        workExperience: true,
        skills: true,
        certifications: true,
      },
    });

    // Get generated resumes count
    const totalResumes = await ctx.db.generatedResume.count({
      where: { userId },
    });

    // Get resumes created this week
    const oneWeekAgo = new Date();
    oneWeekAgo.setDate(oneWeekAgo.getDate() - 7);

    const resumesThisWeek = await ctx.db.generatedResume.count({
      where: {
        userId,
        createdAt: { gte: oneWeekAgo },
      },
    });

    // Get recent resume activity
    const recentResumes = await ctx.db.generatedResume.findMany({
      where: { userId },
      include: {
        template: {
          select: {
            name: true,
          },
        },
      },
      orderBy: { updatedAt: 'desc' },
      take: 5,
    });

    // Calculate profile strength - use existing completion percentage
    const profileStrength = profile?.completionPercentage ?? 0;

    // Mock application data (since we don't have job applications in schema yet)
    // In a real app, you'd fetch this from a JobApplication model
    const applicationStats = {
      totalApplications: 0,
      applicationsThisWeek: 0,
      interviewRequests: 0,
      interviewsThisWeek: 0,
    };

    // Generate AI suggestions based on profile data
    const aiSuggestions = generateAISuggestions(profile);

    // Recent activity combining resume updates and other actions
    const recentActivity = recentResumes.map((resume) => ({
      id: resume.id,
      type: 'resume_updated' as const,
      title: `Updated "${resume.title}" resume`,
      description: `Based on ${resume.template.name} template`,
      timestamp: resume.updatedAt,
    }));

    return {
      stats: {
        totalResumes,
        resumesThisWeek,
        totalApplications: applicationStats.totalApplications,
        applicationsThisWeek: applicationStats.applicationsThisWeek,
        interviewRequests: applicationStats.interviewRequests,
        interviewsThisWeek: applicationStats.interviewsThisWeek,
        profileStrength,
      },
      profile: {
        fullName: profile?.fullName ?? null,
        completionPercentage: profile?.completionPercentage ?? 0,
        isCompleted: profile?.isCompleted ?? false,
        hasEducation: (profile?.education?.length ?? 0) > 0,
        hasWorkExperience: (profile?.workExperience?.length ?? 0) > 0,
        hasSkills: (profile?.skills?.length ?? 0) > 0,
        hasCertifications: (profile?.certifications?.length ?? 0) > 0,
      },
      aiSuggestions,
      recentActivity,
    };
  }),
});

function generateAISuggestions(profile: any) {
  const suggestions = [];

  // Suggest adding technical skills if missing
  if (!profile?.skills?.length || profile.skills.filter((s: any) => s.category === 'technical').length === 0) {
    suggestions.push({
      id: 'add-technical-skills',
      type: 'improvement',
      title: 'Add Technical Skills Section',
      description: 'Highlight your technical expertise to stand out to employers and improve ATS compatibility.',
      action: 'Add Skills',
      priority: 'high',
    });
  }

  // Suggest ATS optimization if profile completion is low
  if ((profile?.completionPercentage ?? 0) < 80) {
    suggestions.push({
      id: 'complete-profile',
      type: 'optimization',
      title: 'Complete Your Profile',
      description: 'A complete profile helps generate better, more personalized resumes.',
      action: 'Complete Profile',
      priority: 'medium',
    });
  }

  // Suggest adding certifications if none exist
  if (!profile?.certifications?.length) {
    suggestions.push({
      id: 'add-certifications',
      type: 'enhancement',
      title: 'Add Professional Certifications',
      description: 'Certifications demonstrate your commitment to professional development.',
      action: 'Add Certifications',
      priority: 'low',
    });
  }

  return suggestions.slice(0, 3); // Limit to top 3 suggestions
}