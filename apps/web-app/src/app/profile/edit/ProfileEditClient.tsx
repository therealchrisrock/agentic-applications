"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { api } from "~/trpc/react";
import { Button } from "@agentic-applications/ui";
import { ArrowLeftIcon } from "@heroicons/react/24/outline";
import { PersonalInfoStep } from "../_components/PersonalInfoStep";
import { EditableEducationStep } from "../_components/EditableEducationStep";
import { EditableWorkExperienceStep } from "../_components/EditableWorkExperienceStep";
import { EditableSkillsStep } from "../_components/EditableSkillsStep";
import { EditableCertificationsStep } from "../_components/EditableCertificationsStep";
import { type ProfileSetupData, type EducationData, type WorkExperienceData, type SkillData, type CertificationData } from "../types";

const SECTIONS = {
  personal: { title: 'Personal Information', available: true },
  education: { title: 'Education', available: true },
  work: { title: 'Work Experience', available: true },
  skills: { title: 'Skills', available: true },
  certifications: { title: 'Certifications', available: true },
};

type SectionKey = keyof typeof SECTIONS;

interface ProfileEditClientProps {
  initialProfile: {
    personalInfo: {
      fullName: string;
      email: string;
      phoneNumber: string;
      location: string;
      website: string;
      linkedin: string;
      github: string;
      summary: string;
    };
    education: EducationData[];
    workExperience: WorkExperienceData[];
    skills: SkillData[];
    certifications: CertificationData[];
  };
  section: string;
}

export function ProfileEditClient({ initialProfile, section }: ProfileEditClientProps) {
  const router = useRouter();
  const sectionKey = section as SectionKey || 'personal';
  
  const [hasUnsavedChanges, setHasUnsavedChanges] = useState(false);
  const [personalInfoData, setPersonalInfoData] = useState(initialProfile.personalInfo);

  // Update mutations
  const updatePersonalInfo = api.profile.updatePersonalInfo.useMutation({
    onSuccess: () => {
      setHasUnsavedChanges(false);
      router.push('/profile');
    },
  });

  // Refetch function for other sections
  const utils = api.useUtils();
  const refetch = () => {
    utils.profile.get.invalidate();
    // Optionally refresh the page or update state
    router.refresh();
  };

  const handleSave = async () => {
    try {
      if (sectionKey === 'personal' && personalInfoData) {
        await updatePersonalInfo.mutateAsync(personalInfoData);
      } else {
        // For other sections, changes are auto-saved via the individual components
        router.push('/profile');
      }
    } catch (error) {
      console.error('Failed to save profile:', error);
    }
  };

  const updatePersonalInfoData = (data: any) => {
    setPersonalInfoData(data);
    setHasUnsavedChanges(true);
  };

  const currentSection = SECTIONS[sectionKey];

  if (!currentSection) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <p className="text-gray-600">Invalid section</p>
          <Link href="/profile">
            <Button variant="outline" className="mt-4">
              <ArrowLeftIcon className="w-4 h-4 mr-2" />
              Back to Profile
            </Button>
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4">
        {/* Header */}
        <div className="mb-8">
          <Link href="/profile">
            <Button variant="outline" className="flex items-center mb-4">
              <ArrowLeftIcon className="w-4 h-4 mr-2" />
              Back to Profile
            </Button>
          </Link>
          
          <div className="flex items-center justify-between">
            <h1 className="text-3xl font-bold text-gray-900">
              Edit {currentSection.title}
            </h1>
            
            {hasUnsavedChanges && sectionKey === 'personal' && (
              <div className="flex items-center space-x-3">
                <span className="text-sm text-amber-600">You have unsaved changes</span>
                <Button onClick={handleSave} disabled={updatePersonalInfo.isPending}>
                  {updatePersonalInfo.isPending ? 'Saving...' : 'Save Changes'}
                </Button>
              </div>
            )}
          </div>
        </div>

        {/* Section Tabs */}
        <div className="mb-6">
          <nav className="flex space-x-8 border-b border-gray-200">
            {Object.entries(SECTIONS).map(([key, { title, available }]) => (
              <Link
                key={key}
                href={`/profile/edit?section=${key}`}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  sectionKey === key
                    ? 'border-blue-500 text-blue-600'
                    : available 
                      ? 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                      : 'border-transparent text-gray-400 cursor-default'
                }`}
              >
                {title}
                {!available && <span className="ml-1 text-xs text-gray-400">(Soon)</span>}
              </Link>
            ))}
          </nav>
        </div>

        {/* Content */}
        <div className="bg-white rounded-lg shadow-lg p-6">
          {sectionKey === 'personal' && (
            <>
              <PersonalInfoStep
                data={{
                  personalInfo: personalInfoData,
                  education: [],
                  workExperience: [],
                  skills: [],
                  certifications: [],
                }}
                updateData={(sectionKey, data) => {
                  if (sectionKey === 'personalInfo') {
                    updatePersonalInfoData(data);
                  }
                }}
                onNext={() => {}} // Not needed in edit mode
                onPrevious={() => {}} // Not needed in edit mode
              />
              
              {/* Save Button */}
              <div className="mt-8 flex justify-end space-x-4">
                <Link href="/profile">
                  <Button variant="outline">
                    Cancel
                  </Button>
                </Link>
                <Button 
                  onClick={handleSave} 
                  disabled={updatePersonalInfo.isPending || !hasUnsavedChanges}
                >
                  {updatePersonalInfo.isPending ? 'Saving...' : 'Save Changes'}
                </Button>
              </div>
            </>
          )}

          {sectionKey === 'education' && (
            <EditableEducationStep
              education={initialProfile.education}
              onUpdate={refetch}
            />
          )}

          {sectionKey === 'work' && (
            <EditableWorkExperienceStep
              workExperience={initialProfile.workExperience}
              onUpdate={refetch}
            />
          )}

          {sectionKey === 'skills' && (
            <EditableSkillsStep
              skills={initialProfile.skills}
              onUpdate={refetch}
            />
          )}

          {sectionKey === 'certifications' && (
            <EditableCertificationsStep
              certifications={initialProfile.certifications}
              onUpdate={refetch}
            />
          )}
        </div>
      </div>
    </div>
  );
}