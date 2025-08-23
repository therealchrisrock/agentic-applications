"use client";

import { useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";

import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  Button,
  Progress,
  Input,
  Textarea,
  Label,
  Checkbox,
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@agentic-applications/ui";

import { Alert, AlertDescription } from "~/components/ui/alert";

import { 
  ChevronLeft, 
  ChevronRight, 
  FileText, 
  User, 
  Briefcase, 
  Sparkles, 
  Check,
  Loader2
} from "lucide-react";

import { api } from "~/trpc/react";
import LexicalResumeEditor from "~/components/editor/LexicalResumeEditor";

const generationSchema = z.object({
  templateId: z.string().min(1, "Please select a template"),
  title: z.string().min(1, "Resume title is required"),
  jobDescription: z.string().optional(),
  targetIndustry: z.string().optional(),
  experienceLevel: z.enum(['entry', 'mid', 'senior', 'executive']).optional(),
  useProfileSections: z.object({
    personalInfo: z.boolean().default(true),
    workExperience: z.boolean().default(true),
    education: z.boolean().default(true),
    skills: z.boolean().default(true),
    certifications: z.boolean().default(true),
  }),
});

type GenerationFormData = z.infer<typeof generationSchema>;

interface GenerationWizardProps {
  onComplete?: (resumeId: string) => void;
  onCancel?: () => void;
}

export function GenerationWizard({ onComplete, onCancel }: GenerationWizardProps) {
  const [currentStep, setCurrentStep] = useState(0);
  const [isGenerating, setIsGenerating] = useState(false);
  const [generatedResume, setGeneratedResume] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  
  const router = useRouter();

  const form = useForm<GenerationFormData>({
    resolver: zodResolver(generationSchema),
    defaultValues: {
      title: "",
      templateId: "",
      jobDescription: "",
      targetIndustry: "",
      useProfileSections: {
        personalInfo: true,
        workExperience: true,
        education: true,
        skills: true,
        certifications: true,
      } as const,
    },
  });

  // Fetch available templates
  const { data: templates, isLoading: templatesLoading } = api.template.getAll.useQuery();

  // Fetch user profile
  const { data: userProfile } = api.profile.get.useQuery();

  // Generate resume mutation
  const generateResume = api.resume.generate.useMutation({
    onSuccess: (data) => {
      setGeneratedResume(data);
      setCurrentStep(4); // Go to preview step
      setIsGenerating(false);
    },
    onError: (error) => {
      setError(error.message);
      setIsGenerating(false);
    },
  });

  const steps = [
    {
      title: "Select Template",
      description: "Choose a template design",
      icon: FileText,
    },
    {
      title: "Profile Data",
      description: "Select what to include",
      icon: User,
    },
    {
      title: "Optimization",
      description: "Add job description (optional)",
      icon: Sparkles,
    },
    {
      title: "Generate",
      description: "Create your resume",
      icon: Briefcase,
    },
    {
      title: "Preview & Edit",
      description: "Review and customize",
      icon: Check,
    },
  ];

  const handleNext = useCallback(() => {
    if (currentStep < steps.length - 1) {
      setCurrentStep(prev => prev + 1);
    }
  }, [currentStep, steps.length]);

  const handlePrevious = useCallback(() => {
    if (currentStep > 0) {
      setCurrentStep(prev => prev - 1);
    }
  }, [currentStep]);

  const handleGenerate = useCallback(async () => {
    const formData = form.getValues() as GenerationFormData;
    setIsGenerating(true);
    setError(null);
    
    try {
      await generateResume.mutateAsync(formData);
    } catch (error) {
      console.error("Generation failed:", error);
    }
  }, [form, generateResume]);

  const handleFinish = useCallback(() => {
    if (generatedResume && onComplete) {
      onComplete(generatedResume.id);
    } else if (generatedResume) {
      router.push(`/resumes/${generatedResume.id}`);
    }
  }, [generatedResume, onComplete, router]);

  const renderStepContent = () => {
    switch (currentStep) {
      case 0:
        return (
          <div className="space-y-4">
            <div>
              <Label htmlFor="template">Choose Template</Label>
              {templatesLoading ? (
                <div className="grid grid-cols-2 md:grid-cols-3 gap-4 mt-2">
                  {[1, 2, 3, 4, 5, 6].map((i) => (
                    <div key={i} className="aspect-[3/4] bg-gray-200 animate-pulse rounded-lg" />
                  ))}
                </div>
              ) : (
                <div className="grid grid-cols-2 md:grid-cols-3 gap-4 mt-2">
                  {templates?.map((template) => (
                    <div
                      key={template.id}
                      className={`
                        cursor-pointer rounded-lg border-2 transition-all hover:shadow-md
                        ${form.watch("templateId") === template.id 
                          ? "border-blue-500 ring-2 ring-blue-200" 
                          : "border-gray-200 hover:border-gray-300"
                        }
                      `}
                      onClick={() => form.setValue("templateId", template.id)}
                    >
                      <div className="aspect-[3/4] rounded-t-lg bg-gray-100 relative overflow-hidden">
                        {template.previewImageUrl && (
                          <img 
                            src={template.previewImageUrl} 
                            alt={template.name}
                            className="w-full h-full object-cover"
                          />
                        )}
                        <div className="absolute inset-0 bg-gradient-to-t from-black/20 to-transparent" />
                      </div>
                      <div className="p-3">
                        <h4 className="font-medium text-sm">{template.name}</h4>
                        <p className="text-xs text-gray-500 capitalize">{template.category}</p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
              {form.formState.errors.templateId && (
                <p className="text-sm text-red-600 mt-1">{form.formState.errors.templateId.message}</p>
              )}
            </div>
            
            <div>
              <Label htmlFor="title">Resume Title</Label>
              <Input
                id="title"
                placeholder="e.g., Software Engineer Resume"
                {...form.register("title")}
                className="mt-1"
              />
              {form.formState.errors.title && (
                <p className="text-sm text-red-600 mt-1">{form.formState.errors.title.message}</p>
              )}
            </div>
          </div>
        );

      case 1:
        return (
          <div className="space-y-4">
            <div>
              <h4 className="font-medium mb-3">Select Profile Sections to Include</h4>
              <div className="space-y-3">
                {[
                  { key: 'personalInfo', label: 'Personal Information', description: 'Name, contact details, summary' },
                  { key: 'workExperience', label: 'Work Experience', description: 'Employment history and achievements' },
                  { key: 'education', label: 'Education', description: 'Academic qualifications' },
                  { key: 'skills', label: 'Skills', description: 'Technical and soft skills' },
                  { key: 'certifications', label: 'Certifications', description: 'Professional certifications and awards' },
                ].map(({ key, label, description }) => (
                  <div key={key} className="flex items-start space-x-3 p-3 rounded-lg border border-gray-200">
                    <Checkbox
                      id={key}
                      checked={form.watch(`useProfileSections.${key}` as any)}
                      onCheckedChange={(checked) => 
                        form.setValue(`useProfileSections.${key}` as any, !!checked)
                      }
                      className="mt-1"
                    />
                    <div className="flex-1">
                      <Label htmlFor={key} className="font-medium">{label}</Label>
                      <p className="text-sm text-gray-500">{description}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {!userProfile && (
              <Alert>
                <AlertDescription>
                  Complete your profile to include personal information in your resume.
                  <Button variant="link" className="p-0 h-auto ml-1" onClick={() => router.push("/profile/setup")}>
                    Set up profile →
                  </Button>
                </AlertDescription>
              </Alert>
            )}
          </div>
        );

      case 2:
        return (
          <div className="space-y-4">
            <div>
              <Label htmlFor="jobDescription">Job Description (Optional)</Label>
              <Textarea
                id="jobDescription"
                placeholder="Paste the job description here to get AI-optimized content..."
                {...form.register("jobDescription")}
                rows={8}
                className="mt-1"
              />
              <p className="text-sm text-gray-500 mt-1">
                Adding a job description will help AI tailor your resume content to match the role requirements.
              </p>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label htmlFor="targetIndustry">Target Industry (Optional)</Label>
                <Input
                  id="targetIndustry"
                  placeholder="e.g., Technology, Healthcare"
                  {...form.register("targetIndustry")}
                  className="mt-1"
                />
              </div>
              
              <div>
                <Label htmlFor="experienceLevel">Experience Level (Optional)</Label>
                <Select 
                  value={form.watch("experienceLevel") || ""} 
                  onValueChange={(value) => form.setValue("experienceLevel", value as any)}
                >
                  <SelectTrigger className="mt-1">
                    <SelectValue placeholder="Select level" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="entry">Entry Level</SelectItem>
                    <SelectItem value="mid">Mid Level</SelectItem>
                    <SelectItem value="senior">Senior Level</SelectItem>
                    <SelectItem value="executive">Executive</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>
          </div>
        );

      case 3:
        return (
          <div className="space-y-6 text-center">
            <div>
              <h4 className="text-lg font-medium mb-2">Ready to Generate Your Resume</h4>
              <p className="text-gray-600 mb-6">
                Click the button below to create your professional resume. This may take a few moments.
              </p>
              
              <div className="bg-gray-50 rounded-lg p-4 space-y-2 text-sm text-left max-w-md mx-auto">
                <div className="flex justify-between">
                  <span>Template:</span>
                  <span className="font-medium">
                    {templates?.find(t => t.id === form.watch("templateId"))?.name}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span>Title:</span>
                  <span className="font-medium">{form.watch("title")}</span>
                </div>
                <div className="flex justify-between">
                  <span>AI Enhanced:</span>
                  <span className="font-medium">
                    {form.watch("jobDescription") ? "Yes" : "No"}
                  </span>
                </div>
              </div>
            </div>

            {error && (
              <Alert>
                <AlertDescription className="text-red-600">{error}</AlertDescription>
              </Alert>
            )}

            <Button
              onClick={handleGenerate}
              disabled={isGenerating}
              className="w-full max-w-xs"
              size="lg"
            >
              {isGenerating ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Generating Resume...
                </>
              ) : (
                <>
                  <Sparkles className="w-4 h-4 mr-2" />
                  Generate Resume
                </>
              )}
            </Button>
          </div>
        );

      case 4:
        return (
          <div className="space-y-4">
            <div className="text-center mb-6">
              <h4 className="text-lg font-medium mb-2">Your Resume is Ready!</h4>
              <p className="text-gray-600">
                Review your generated resume below. You can edit it directly using the Lexical editor.
              </p>
            </div>

            {generatedResume && (
              <div className="border rounded-lg overflow-hidden">
                <LexicalResumeEditor
                  resumeId={generatedResume.id}
                  initialContent={generatedResume.content}
                  templateStyles="bg-white"
                />
              </div>
            )}
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="max-w-4xl mx-auto p-6">
      <div className="mb-8">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-2xl font-bold">Create New Resume</h2>
          {onCancel && (
            <Button variant="outline" onClick={onCancel}>
              Cancel
            </Button>
          )}
        </div>
        
        <Progress value={(currentStep / (steps.length - 1)) * 100} className="mb-4" />
        
        <div className="flex items-center justify-between text-sm">
          {steps.map((step, index) => (
            <div
              key={index}
              className={`flex items-center space-x-2 ${
                index <= currentStep ? "text-blue-600" : "text-gray-400"
              }`}
            >
              {(() => {
                const IconComponent = step.icon;
                return <IconComponent className="w-4 h-4" />;
              })()}
              <span className="hidden sm:inline">{step.title}</span>
            </div>
          ))}
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            {(() => {
              const IconComponent = steps[currentStep]?.icon;
              return IconComponent ? <IconComponent className="w-5 h-5" /> : null;
            })()}
            <span>{steps[currentStep]?.title}</span>
          </CardTitle>
          <p className="text-gray-600">{steps[currentStep]?.description}</p>
        </CardHeader>
        <CardContent>
          {renderStepContent()}
        </CardContent>
      </Card>

      <div className="flex justify-between mt-6">
        <Button
          variant="outline"
          onClick={handlePrevious}
          disabled={currentStep === 0 || isGenerating}
        >
          <ChevronLeft className="w-4 h-4 mr-2" />
          Previous
        </Button>

        {currentStep < 3 && (
          <Button
            onClick={handleNext}
            disabled={
              (currentStep === 0 && (!form.watch("templateId") || !form.watch("title"))) ||
              isGenerating
            }
          >
            Next
            <ChevronRight className="w-4 h-4 ml-2" />
          </Button>
        )}

        {currentStep === 4 && (
          <Button onClick={handleFinish}>
            <Check className="w-4 h-4 mr-2" />
            Finish & Edit
          </Button>
        )}
      </div>
    </div>
  );
}

export default GenerationWizard;