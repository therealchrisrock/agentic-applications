import { redirect } from "next/navigation";
import { auth } from "~/server/auth";
import { api } from "~/trpc/server";
import { ProfileEditClient } from "./ProfileEditClient";

interface ProfileEditServerProps {
  section: string;
}

export async function ProfileEditServer({ section }: ProfileEditServerProps) {
  const session = await auth();
  
  if (!session) {
    redirect("/api/auth/signin");
  }

  // Fetch profile data on the server
  const profile = await api.profile.get();
  
  if (!profile) {
    redirect("/profile");
  }

  // Transform the data on the server side
  const serverProfile = {
    ...profile,
    personalInfo: {
      fullName: profile.fullName || "",
      email: profile.email || "",
      phoneNumber: profile.phoneNumber || "",
      location: profile.location || "",
      website: profile.website || "",
      linkedin: profile.linkedin || "",
      github: profile.github || "",
      summary: profile.summary || "",
    },
    education: (profile.education || []).map(edu => ({
      id: edu.id || "",
      institution: edu.institution || "",
      degree: edu.degree || "",
      fieldOfStudy: edu.fieldOfStudy || "",
      startDate: edu.startDate ? edu.startDate.toISOString().split('T')[0] : "",
      endDate: edu.endDate ? edu.endDate.toISOString().split('T')[0] : "",
      isCurrent: edu.isCurrent || false,
      description: edu.description || "",
      gpa: edu.gpa || "",
    })),
    workExperience: (profile.workExperience || []).map(work => ({
      id: work.id || "",
      company: work.company || "",
      position: work.position || "",
      location: work.location || "",
      startDate: work.startDate ? work.startDate.toISOString().split('T')[0] : "",
      endDate: work.endDate ? work.endDate.toISOString().split('T')[0] : "",
      isCurrent: work.isCurrent || false,
      description: work.description || "",
      achievements: work.achievements || "",
    })),
    skills: (profile.skills || []).map(skill => ({
      id: skill.id || "",
      name: skill.name || "",
      category: skill.category as "technical" | "soft" | "language",
      level: skill.level ? (skill.level as "beginner" | "intermediate" | "advanced" | "expert") : undefined,
    })),
    certifications: (profile.certifications || []).map(cert => ({
      id: cert.id || "",
      name: cert.name || "",
      issuer: cert.issuer || "",
      issueDate: cert.issueDate ? cert.issueDate.toISOString().split('T')[0] : "",
      expirationDate: cert.expirationDate ? cert.expirationDate.toISOString().split('T')[0] : "",
      credentialId: cert.credentialId || "",
      credentialUrl: cert.credentialUrl || "",
    })),
  };

  return <ProfileEditClient initialProfile={serverProfile} section={section} />;
}