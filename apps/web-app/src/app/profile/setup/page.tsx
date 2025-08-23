"use client";

import { useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { api } from "~/trpc/react";
import { Button } from "@agentic-applications/ui";
import { PersonalInfoStep } from "../_components/PersonalInfoStep";
import { EducationStep } from "../_components/EducationStep";
import { WorkExperienceStep } from "../_components/WorkExperienceStep";
import { SkillsStep } from "../_components/SkillsStep";
import { CertificationsStep } from "../_components/CertificationsStep";
import { ReviewStep } from "../_components/ReviewStep";
import { type ProfileSetupData } from "../types";

const STEPS = [
  { id: 'personal', title: 'Personal Info', component: PersonalInfoStep },
  { id: 'education', title: 'Education', component: EducationStep },
  { id: 'work', title: 'Work Experience', component: WorkExperienceStep },
  { id: 'skills', title: 'Skills', component: SkillsStep },
  { id: 'certifications', title: 'Certifications', component: CertificationsStep },
  { id: 'review', title: 'Review', component: ReviewStep },
];

export default function ProfileSetupPage() {
  const [currentStep, setCurrentStep] = useState(0);
  const [profileData, setProfileData] = useState<ProfileSetupData>({
    personalInfo: {
      fullName: "",
      email: "",
      phoneNumber: "",
      location: "",
      website: "",
      linkedin: "",
      github: "",
      summary: "",
    },
    education: [],
    workExperience: [],
    skills: [],
    certifications: [],
  });

  const router = useRouter();
  const createProfile = api.profile.create.useMutation({
    onSuccess: () => {
      router.push("/profile");
    },
  });

  const handleNext = () => {
    if (currentStep < STEPS.length - 1) {
      setCurrentStep(currentStep + 1);
    }
  };

  const handlePrevious = () => {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1);
    }
  };

  const handleComplete = async () => {
    try {
      await createProfile.mutateAsync({
        ...profileData.personalInfo,
      });
    } catch (error) {
      console.error("Failed to create profile:", error);
    }
  };

  const updateProfileData = useCallback((section: keyof ProfileSetupData, data: any) => {
    setProfileData(prev => ({
      ...prev,
      [section]: data,
    }));
  }, []);

  const CurrentStepComponent = STEPS[currentStep]?.component;
  const isLastStep = currentStep === STEPS.length - 1;

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4">
        {/* Progress Bar */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-4">
            {STEPS.map((step, index) => (
              <div key={step.id} className="flex items-center">
                <div
                  className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium ${
                    index <= currentStep
                      ? "bg-blue-600 text-white"
                      : "bg-gray-200 text-gray-400"
                  }`}
                >
                  {index + 1}
                </div>
                <span
                  className={`ml-2 text-sm font-medium ${
                    index <= currentStep ? "text-blue-600" : "text-gray-400"
                  }`}
                >
                  {step.title}
                </span>
                {index < STEPS.length - 1 && (
                  <div
                    className={`w-12 h-0.5 mx-4 ${
                      index < currentStep ? "bg-blue-600" : "bg-gray-200"
                    }`}
                  />
                )}
              </div>
            ))}
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-blue-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${((currentStep + 1) / STEPS.length) * 100}%` }}
            />
          </div>
        </div>

        {/* Step Content */}
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h1 className="text-2xl font-bold text-gray-900 mb-6">
            {STEPS[currentStep]?.title}
          </h1>

          {CurrentStepComponent && (
            <CurrentStepComponent
              data={profileData}
              updateData={updateProfileData}
              onNext={handleNext}
              onPrevious={handlePrevious}
            />
          )}

          {/* Navigation */}
          <div className="flex justify-between mt-8">
            <Button
              variant="outline"
              onClick={handlePrevious}
              disabled={currentStep === 0}
            >
              Previous
            </Button>

            {isLastStep ? (
              <Button
                onClick={handleComplete}
                disabled={createProfile.isPending}
              >
                {createProfile.isPending ? "Creating Profile..." : "Complete Setup"}
              </Button>
            ) : (
              <Button onClick={handleNext}>
                Next
              </Button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}