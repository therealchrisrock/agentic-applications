// Profile setup types
export interface PersonalInfoData {
  fullName: string;
  email: string;
  phoneNumber: string;
  location: string;
  website: string;
  linkedin: string;
  github: string;
  summary: string;
}

export interface EducationData {
  id: string;
  institution: string;
  degree: string;
  fieldOfStudy: string;
  startDate: string;
  endDate: string;
  isCurrent: boolean;
  description: string;
  gpa: string;
}

export interface WorkExperienceData {
  id: string;
  company: string;
  position: string;
  location: string;
  startDate: string;
  endDate: string;
  isCurrent: boolean;
  description: string;
  achievements: string;
}

export interface SkillData {
  id: string;
  name: string;
  category: "technical" | "soft" | "language";
  level?: "beginner" | "intermediate" | "advanced" | "expert";
}

export interface CertificationData {
  id: string;
  name: string;
  issuer: string;
  issueDate: string;
  expirationDate: string;
  credentialId: string;
  credentialUrl: string;
}

export interface ProfileSetupData {
  personalInfo: PersonalInfoData;
  education: EducationData[];
  workExperience: WorkExperienceData[];
  skills: SkillData[];
  certifications: CertificationData[];
}

export interface ProfileStepProps {
  data: ProfileSetupData;
  updateData: (section: keyof ProfileSetupData, data: any) => void;
  onNext: () => void;
  onPrevious: () => void;
}