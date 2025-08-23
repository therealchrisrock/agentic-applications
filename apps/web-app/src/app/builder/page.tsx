"use client";

import { useRouter } from "next/navigation";
import GenerationWizard from "~/components/resume/GenerationWizard";

export default function ResumeBuilderPage() {
  const router = useRouter();

  const handleWizardComplete = (resumeId: string) => {
    router.push(`/resumes/${resumeId}`);
  };

  const handleCancel = () => {
    router.push('/dashboard');
  };

  return (
    <GenerationWizard 
      onComplete={handleWizardComplete}
      onCancel={handleCancel}
    />
  );
}