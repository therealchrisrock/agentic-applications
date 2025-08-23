"use client"

import { useState } from "react"
import { Button, Card, CardContent, Progress, Input, Label, Textarea, Badge, Checkbox } from "@agentic-applications/ui"
import {
  CheckCircle,
  Upload,
  FileText,
  User,
  Briefcase,
  GraduationCap,
  Award,
  ArrowRight,
  ArrowLeft,
  Sparkles,
  AlertCircle,
} from "lucide-react"
import { useRouter } from "next/navigation"
import { api } from "~/trpc/react"

const steps = [
  { id: 1, title: "Welcome", description: "Get started with your resume" },
  { id: 2, title: "Upload Resume", description: "Upload existing resume (optional)" },
  { id: 3, title: "Personal Info", description: "Basic information" },
  { id: 4, title: "Experience", description: "Work history" },
  { id: 5, title: "Education", description: "Educational background" },
  { id: 6, title: "Skills", description: "Key competencies" },
  { id: 7, title: "Review", description: "Confirm your information" },
]

export default function WelcomePage() {
  const [currentStep, setCurrentStep] = useState(1)
  const [uploadedFile, setUploadedFile] = useState<File | null>(null)
  const [extractedData, setExtractedData] = useState<any>(null)
  const [isProcessing, setIsProcessing] = useState(false)
  const [processingError, setProcessingError] = useState<string | null>(null)
  const [saveResume, setSaveResume] = useState(true)
  const [isCompleting, setIsCompleting] = useState(false)
  const [formData, setFormData] = useState({
    firstName: "",
    lastName: "",
    email: "",
    phone: "",
    location: "",
    summary: "",
    experience: [{ company: "", position: "", duration: "", description: "" }],
    education: [{ school: "", degree: "", year: "", gpa: "" }],
    skills: [] as string[],
  })
  const router = useRouter()
  const populateFromOCR = api.profile.populateFromOCR.useMutation()

  const progress = (currentStep / steps.length) * 100

  const handleFileUpload = async (file: File) => {
    setUploadedFile(file)
    setIsProcessing(true)
    setProcessingError(null)

    try {
      // Upload file to new upload endpoint that handles both OCR and storage
      const formData = new FormData()
      formData.append('file', file)
      formData.append('saveForFutureUse', saveResume.toString())

      const response = await fetch('/api/upload-resume', {
        method: 'POST',
        body: formData,
      })

      const result = await response.json()

      if (!response.ok) {
        throw new Error(result.error || 'Failed to process resume')
      }

      if (result.success && result.data) {
        setExtractedData(result.data)
        
        // Update form data with extracted information
        const personalInfo = result.data.personal_info
        if (personalInfo) {
          const nameParts = personalInfo.full_name?.split(' ') || []
          setFormData(prev => ({
            ...prev,
            firstName: nameParts[0] || "",
            lastName: nameParts.slice(1).join(' ') || "",
            email: personalInfo.email || "",
            phone: personalInfo.phone_number || "",
            location: personalInfo.location || "",
            summary: personalInfo.summary || "",
            experience: result.data.work_experience?.map((work: any) => ({
              company: work.company || "",
              position: work.position || "",
              duration: work.is_current ? `${work.start_date || ""} - Present` : `${work.start_date || ""} - ${work.end_date || ""}`,
              description: work.description || work.achievements || "",
            })) || [],
            education: result.data.education?.map((edu: any) => ({
              school: edu.institution || "",
              degree: edu.degree || "",
              year: edu.end_date || "",
              gpa: edu.gpa || "",
            })) || [],
            skills: result.data.skills?.map((skill: any) => skill.name).filter(Boolean) || [],
          }))
        }
      }
    } catch (error) {
      console.error('Resume upload error:', error)
      setProcessingError(error instanceof Error ? error.message : 'Failed to process resume')
    } finally {
      setIsProcessing(false)
    }
  }

  const nextStep = () => {
    if (currentStep < steps.length) {
      setCurrentStep(currentStep + 1)
    }
  }

  const prevStep = () => {
    if (currentStep > 1) {
      setCurrentStep(currentStep - 1)
    }
  }

  const handleComplete = async () => {
    setIsCompleting(true)
    
    try {
      // Prepare the profile data to save
      const profileData = {
        personalInfo: {
          fullName: `${formData.firstName} ${formData.lastName}`.trim() || null,
          email: formData.email || null,
          phoneNumber: formData.phone || null,
          location: formData.location || null,
          website: null,
          linkedin: null,
          github: null,
          summary: formData.summary || null,
        },
        workExperience: formData.experience.filter(exp => exp.company).map(exp => ({
          company: exp.company,
          position: exp.position,
          location: null,
          startDate: exp.duration.split(' - ')[0] || null,
          endDate: exp.duration.includes('Present') ? null : exp.duration.split(' - ')[1] || null,
          isCurrent: exp.duration.includes('Present'),
          description: exp.description || null,
          achievements: null,
        })),
        education: formData.education.filter(edu => edu.school).map(edu => ({
          institution: edu.school,
          degree: edu.degree || null,
          fieldOfStudy: null,
          startDate: null,
          endDate: edu.year || null,
          isCurrent: false,
          description: null,
          gpa: edu.gpa || null,
        })),
        skills: formData.skills.map(skill => ({
          name: skill,
          category: "technical" as const,
          level: null,
        })),
        certifications: [],
        // Include original resume info if it was saved from extracted data
        ...(extractedData?.originalResume && { originalResume: extractedData.originalResume }),
      }

      // Save the profile data
      await populateFromOCR.mutateAsync(profileData)
      
      // Redirect to dashboard after successful save
      router.push("/dashboard")
    } catch (error) {
      console.error('Failed to save profile:', error)
      // Show error but still allow retry
      setProcessingError("Failed to save profile. Please try again.")
    } finally {
      setIsCompleting(false)
    }
  }

  const renderStepContent = () => {
    switch (currentStep) {
      case 1:
        return (
          <div className="text-center space-y-6">
            <div className="w-24 h-24 bg-primary/10 rounded-full flex items-center justify-center mx-auto">
              <Sparkles className="w-12 h-12 text-primary" />
            </div>
            <div>
              <h2 className="text-3xl font-bold text-foreground mb-4">Welcome to ResumeAI</h2>
              <p className="text-lg text-muted-foreground max-w-md mx-auto">
                Let's create your perfect resume in just a few minutes. We'll guide you through each step.
              </p>
            </div>
            <div className="bg-card p-6 rounded-lg border">
              <h3 className="font-semibold mb-3">What we'll collect:</h3>
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div className="flex items-center gap-2">
                  <User className="w-4 h-4 text-primary" />
                  <span>Personal Information</span>
                </div>
                <div className="flex items-center gap-2">
                  <Briefcase className="w-4 h-4 text-primary" />
                  <span>Work Experience</span>
                </div>
                <div className="flex items-center gap-2">
                  <GraduationCap className="w-4 h-4 text-primary" />
                  <span>Education</span>
                </div>
                <div className="flex items-center gap-2">
                  <Award className="w-4 h-4 text-primary" />
                  <span>Skills & Achievements</span>
                </div>
              </div>
            </div>
          </div>
        )

      case 2:
        return (
          <div className="space-y-6">
            <div className="text-center">
              <h2 className="text-2xl font-bold mb-2">Upload Your Resume</h2>
              <p className="text-muted-foreground">
                Have an existing resume? Upload it and we'll extract the information automatically.
              </p>
            </div>

            {!uploadedFile ? (
              <div className="border-2 border-dashed border-border rounded-lg p-8 text-center hover:border-primary/50 transition-colors relative">
                <Upload className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
                <div className="space-y-2">
                  <p className="text-lg font-medium">Drop your resume here</p>
                  <p className="text-sm text-muted-foreground">or click to browse</p>
                  <p className="text-xs text-muted-foreground">Supports PDF, DOC, DOCX files</p>
                </div>
                <input
                  type="file"
                  accept=".pdf,.doc,.docx"
                  onChange={(e) => e.target.files?.[0] && handleFileUpload(e.target.files[0])}
                  className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                />
              </div>
            ) : (
              <div className="space-y-4">
                <div className="flex items-center gap-3 p-4 bg-card rounded-lg border">
                  <FileText className="w-8 h-8 text-primary" />
                  <div className="flex-1">
                    <p className="font-medium">{uploadedFile.name}</p>
                    <p className="text-sm text-muted-foreground">{(uploadedFile.size / 1024 / 1024).toFixed(2)} MB</p>
                  </div>
                  {!isProcessing && extractedData && <CheckCircle className="w-6 h-6 text-primary" />}
                </div>

                {isProcessing && (
                  <div className="text-center space-y-3">
                    <div className="w-8 h-8 border-2 border-primary border-t-transparent rounded-full animate-spin mx-auto"></div>
                    <p className="text-sm text-muted-foreground">Processing your resume...</p>
                  </div>
                )}

                {processingError && (
                  <div className="bg-destructive/10 p-4 rounded-lg border border-destructive/20">
                    <div className="flex items-center gap-2 mb-2">
                      <AlertCircle className="w-5 h-5 text-destructive" />
                      <span className="font-medium text-destructive">Processing Failed</span>
                    </div>
                    <p className="text-sm text-muted-foreground">{processingError}</p>
                    <Button
                      variant="outline" 
                      size="sm" 
                      className="mt-3"
                      onClick={() => {
                        setUploadedFile(null)
                        setProcessingError(null)
                        setExtractedData(null)
                      }}
                    >
                      Try Another File
                    </Button>
                  </div>
                )}

                {extractedData && (
                  <div className="bg-primary/5 p-4 rounded-lg border border-primary/20">
                    <div className="flex items-center gap-2 mb-3">
                      <CheckCircle className="w-5 h-5 text-primary" />
                      <span className="font-medium text-primary">Information Extracted Successfully</span>
                    </div>
                    <div className="grid grid-cols-2 gap-4 text-sm mb-4">
                      <div>
                        <span className="font-medium">Name:</span> {extractedData.personal_info?.full_name || 'Not found'}
                      </div>
                      <div>
                        <span className="font-medium">Email:</span> {extractedData.personal_info?.email || 'Not found'}
                      </div>
                      <div>
                        <span className="font-medium">Experience:</span> {extractedData.work_experience?.length || 0} positions
                      </div>
                      <div>
                        <span className="font-medium">Skills:</span> {extractedData.skills?.length || 0} skills
                      </div>
                      <div>
                        <span className="font-medium">Education:</span> {extractedData.education?.length || 0} entries
                      </div>
                      <div>
                        <span className="font-medium">Certifications:</span> {extractedData.certifications?.length || 0} items
                      </div>
                    </div>
                    <div className="flex items-center space-x-2 pt-2 border-t border-primary/20">
                      <Checkbox 
                        id="save-resume" 
                        checked={saveResume} 
                        onCheckedChange={(checked) => setSaveResume(checked === true)}
                      />
                      <Label 
                        htmlFor="save-resume" 
                        className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70"
                      >
                        Save this resume for future use
                      </Label>
                    </div>
                  </div>
                )}
              </div>
            )}

            <div className="text-center">
              <Button variant="outline" onClick={nextStep}>
                Skip for now
              </Button>
            </div>
          </div>
        )

      case 3:
        return (
          <div className="space-y-6">
            <div className="text-center">
              <h2 className="text-2xl font-bold mb-2">Personal Information</h2>
              <p className="text-muted-foreground">Let's start with your basic details</p>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label htmlFor="firstName">First Name</Label>
                <Input
                  id="firstName"
                  value={formData.firstName}
                  onChange={(e) => setFormData({ ...formData, firstName: e.target.value })}
                  placeholder="John"
                />
              </div>
              <div>
                <Label htmlFor="lastName">Last Name</Label>
                <Input
                  id="lastName"
                  value={formData.lastName}
                  onChange={(e) => setFormData({ ...formData, lastName: e.target.value })}
                  placeholder="Doe"
                />
              </div>
            </div>

            <div>
              <Label htmlFor="email">Email Address</Label>
              <Input
                id="email"
                type="email"
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                placeholder="john.doe@email.com"
              />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label htmlFor="phone">Phone Number</Label>
                <Input
                  id="phone"
                  value={formData.phone}
                  onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                  placeholder="(555) 123-4567"
                />
              </div>
              <div>
                <Label htmlFor="location">Location</Label>
                <Input
                  id="location"
                  value={formData.location}
                  onChange={(e) => setFormData({ ...formData, location: e.target.value })}
                  placeholder="San Francisco, CA"
                />
              </div>
            </div>

            <div>
              <Label htmlFor="summary">Professional Summary</Label>
              <Textarea
                id="summary"
                value={formData.summary}
                onChange={(e) => setFormData({ ...formData, summary: e.target.value })}
                placeholder="Brief overview of your professional background and goals..."
                rows={4}
              />
            </div>
          </div>
        )

      case 7:
        return (
          <div className="space-y-6">
            <div className="text-center">
              <div className="w-16 h-16 bg-primary/10 rounded-full flex items-center justify-center mx-auto mb-4">
                <CheckCircle className="w-8 h-8 text-primary" />
              </div>
              <h2 className="text-2xl font-bold mb-2">Review Your Profile</h2>
              <p className="text-muted-foreground">
                Please review your information below. Click "Complete Setup" to save your profile and continue to the dashboard.
              </p>
            </div>

            <div className="bg-card p-6 rounded-lg border space-y-4">
              <h3 className="font-semibold">Profile Summary</h3>
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <span className="font-medium">Name:</span> {formData.firstName} {formData.lastName}
                </div>
                <div>
                  <span className="font-medium">Email:</span> {formData.email}
                </div>
                <div>
                  <span className="font-medium">Experience:</span> {formData.experience.length} positions
                </div>
                <div>
                  <span className="font-medium">Education:</span> {formData.education.length} degrees
                </div>
              </div>
              {formData.skills.length > 0 && (
                <div>
                  <span className="font-medium text-sm">Skills:</span>
                  <div className="flex flex-wrap gap-2 mt-2">
                    {formData.skills.slice(0, 6).map((skill, index) => (
                      <Badge key={index} variant="secondary">
                        {skill}
                      </Badge>
                    ))}
                    {formData.skills.length > 6 && <Badge variant="outline">+{formData.skills.length - 6} more</Badge>}
                  </div>
                </div>
              )}
            </div>

            <div className="text-center space-y-4">
              {processingError && (
                <p className="text-sm text-destructive">{processingError}</p>
              )}
            </div>
          </div>
        )

      default:
        return (
          <div className="text-center space-y-6">
            <h2 className="text-2xl font-bold">Step {currentStep}</h2>
            <p className="text-muted-foreground">This step is under construction.</p>
          </div>
        )
    }
  }

  return (
    <div className="min-h-screen bg-background">
      <div className="container mx-auto px-4 py-8 max-w-2xl">
        {/* Progress Header */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-4">
            <h1 className="text-sm font-medium text-muted-foreground">
              Step {currentStep} of {steps.length}
            </h1>
            <span className="text-sm font-medium text-muted-foreground">{Math.round(progress)}% Complete</span>
          </div>
          <Progress value={progress} className="h-2" />
          <div className="flex justify-between mt-2">
            {steps.map((step) => (
              <div
                key={step.id}
                className={`text-xs text-center ${step.id <= currentStep ? "text-primary" : "text-muted-foreground"}`}
              >
                <div
                  className={`w-2 h-2 rounded-full mx-auto mb-1 ${
                    step.id <= currentStep ? "bg-primary" : "bg-muted-foreground/30"
                  }`}
                />
                <span className="hidden sm:block">{step.title}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Step Content */}
        <Card>
          <CardContent className="p-8">{renderStepContent()}</CardContent>
        </Card>

        {/* Navigation */}
        <div className="flex justify-between mt-6">
          <Button
            variant="outline"
            onClick={prevStep}
            disabled={currentStep === 1}
            className="flex items-center gap-2 bg-transparent"
          >
            <ArrowLeft className="w-4 h-4" />
            Previous
          </Button>

          {currentStep < steps.length ? (
            <Button onClick={nextStep} disabled={isProcessing} className="flex items-center gap-2">
              Next
              <ArrowRight className="w-4 h-4" />
            </Button>
          ) : (
            <Button 
              onClick={handleComplete} 
              className="flex items-center gap-2"
              disabled={isCompleting}
            >
              {isCompleting ? (
                <>Saving Profile...</>
              ) : (
                <>
                  Complete Setup
                  <CheckCircle className="w-4 h-4" />
                </>
              )}
            </Button>
          )}
        </div>
      </div>
    </div>
  )
}