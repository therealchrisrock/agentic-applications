"use client";

import { useState, useRef } from "react";
import { Button, Checkbox, Label } from "@agentic-applications/ui";
import { 
  DocumentPlusIcon, 
  CloudArrowUpIcon,
  ExclamationCircleIcon,
  CheckCircleIcon,
} from "@heroicons/react/24/outline";
import { api } from "~/trpc/react";

interface ResumeUploadProps {
  onSuccess?: () => void;
  onError?: (error: string) => void;
  className?: string;
}

export default function ResumeUpload({ onSuccess, onError, className = "" }: ResumeUploadProps) {
  const [isUploading, setIsUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<'idle' | 'uploading' | 'processing' | 'success' | 'error'>('idle');
  const [errorMessage, setErrorMessage] = useState<string>("");
  const [uploadProgress, setUploadProgress] = useState(0);
  const [saveResume, setSaveResume] = useState(true);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const populateFromOCR = api.profile.populateFromOCR.useMutation({
    onSuccess: () => {
      setUploadStatus('success');
      setUploadProgress(100);
      setTimeout(() => {
        onSuccess?.();
      }, 1500);
    },
    onError: (error) => {
      setUploadStatus('error');
      setErrorMessage(error.message || 'Failed to populate profile');
      onError?.(error.message || 'Failed to populate profile');
    }
  });

  const handleFileSelect = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    // Validate file type
    if (file.type !== 'application/pdf') {
      setUploadStatus('error');
      setErrorMessage('Please upload a PDF file only.');
      return;
    }

    // Validate file size (10MB limit)
    if (file.size > 10 * 1024 * 1024) {
      setUploadStatus('error');
      setErrorMessage('File size must be less than 10MB.');
      return;
    }

    await processResume(file);
  };

  const processResume = async (file: File) => {
    try {
      setIsUploading(true);
      setUploadStatus('uploading');
      setErrorMessage("");
      setUploadProgress(0);

      // Create FormData for file upload
      const formData = new FormData();
      formData.append('file', file);
      formData.append('saveForFutureUse', saveResume.toString());

      // Simulate upload progress
      const progressInterval = setInterval(() => {
        setUploadProgress(prev => Math.min(prev + 10, 70));
      }, 200);

      // Upload to new upload-resume API that handles both OCR and S3 storage
      const response = await fetch('/api/upload-resume', {
        method: 'POST',
        body: formData,
      });

      clearInterval(progressInterval);

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || 'Failed to process resume');
      }

      setUploadStatus('processing');
      setUploadProgress(80);

      const result = await response.json();

      if (!result.success || !result.data) {
        throw new Error('No data extracted from resume');
      }

      // Transform OCR data to match the tRPC input schema
      const transformedData = {
        personalInfo: {
          fullName: result.data.personal_info?.full_name || null,
          email: result.data.personal_info?.email || null,
          phoneNumber: result.data.personal_info?.phone_number || null,
          location: result.data.personal_info?.location || null,
          website: result.data.personal_info?.website || null,
          linkedin: result.data.personal_info?.linkedin || null,
          github: result.data.personal_info?.github || null,
          summary: result.data.personal_info?.summary || null,
        },
        workExperience: (result.data.work_experience || []).map((work: any) => ({
          company: work.company,
          position: work.position,
          location: work.location || null,
          startDate: work.start_date || null,
          endDate: work.end_date || null,
          isCurrent: work.is_current || false,
          description: work.description || null,
          achievements: work.achievements || null,
        })),
        education: (result.data.education || []).map((edu: any) => ({
          institution: edu.institution,
          degree: edu.degree || null,
          fieldOfStudy: edu.field_of_study || null,
          startDate: edu.start_date || null,
          endDate: edu.end_date || null,
          isCurrent: edu.is_current || false,
          description: edu.description || null,
          gpa: edu.gpa || null,
        })),
        skills: (result.data.skills || []).map((skill: any) => ({
          name: skill.name,
          category: skill.category as "technical" | "soft" | "language",
          level: skill.level as "beginner" | "intermediate" | "advanced" | "expert" | null,
        })),
        certifications: (result.data.certifications || []).map((cert: any) => ({
          name: cert.name,
          issuer: cert.issuer,
          issueDate: cert.issue_date || null,
          expirationDate: cert.expiration_date || null,
          credentialId: cert.credential_id || null,
          credentialUrl: cert.credential_url || null,
        })),
        // Include original resume metadata if it was saved
        ...(result.resumeSaved && result.fileInfo && {
          originalResume: {
            url: result.fileInfo.url,
            filename: result.fileInfo.fileName,
            size: result.fileInfo.fileSize,
            type: result.fileInfo.contentType,
            uploadedAt: new Date(),
          },
        }),
      };

      // Save to profile via tRPC
      await populateFromOCR.mutateAsync(transformedData);

    } catch (error) {
      setUploadStatus('error');
      setErrorMessage(error instanceof Error ? error.message : 'An unexpected error occurred');
      onError?.(error instanceof Error ? error.message : 'An unexpected error occurred');
    } finally {
      setIsUploading(false);
      // Reset file input
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  const handleUploadClick = () => {
    fileInputRef.current?.click();
  };

  const resetUpload = () => {
    setUploadStatus('idle');
    setErrorMessage('');
    setUploadProgress(0);
  };

  return (
    <div className={`w-full ${className}`}>
      {/* Hidden file input */}
      <input
        ref={fileInputRef}
        type="file"
        accept=".pdf"
        onChange={handleFileSelect}
        className="hidden"
        disabled={isUploading}
      />

      {uploadStatus === 'idle' && (
        <div className="text-center">
          <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 hover:border-blue-400 transition-colors">
            <DocumentPlusIcon className="h-16 w-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Upload Your Resume
            </h3>
            <p className="text-gray-600 mb-6">
              Upload your PDF resume and we'll automatically extract and populate your profile information
            </p>
            <Button onClick={handleUploadClick} className="flex items-center mx-auto">
              <CloudArrowUpIcon className="w-5 h-5 mr-2" />
              Choose PDF File
            </Button>
            <p className="text-sm text-gray-500 mt-4">
              Supports PDF files up to 10MB
            </p>
          </div>
          
          <div className="mt-6 flex items-center space-x-2 justify-center">
            <Checkbox 
              id="save-resume-profile" 
              checked={saveResume} 
              onCheckedChange={(checked) => setSaveResume(checked === true)}
            />
            <Label 
              htmlFor="save-resume-profile" 
              className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70"
            >
              Save this resume for future use
            </Label>
          </div>
          
          <div className="mt-4 flex items-center justify-center">
            <div className="border-t border-gray-300 flex-grow"></div>
            <span className="px-4 text-sm text-gray-500 bg-gray-50">or</span>
            <div className="border-t border-gray-300 flex-grow"></div>
          </div>
          
          <div className="mt-4 text-center">
            <p className="text-gray-600 mb-4">Prefer to create your profile manually?</p>
            <Button variant="outline" onClick={() => window.location.href = '/profile/setup'}>
              <DocumentPlusIcon className="w-4 h-4 mr-2" />
              Create Profile Manually
            </Button>
          </div>
        </div>
      )}

      {(uploadStatus === 'uploading' || uploadStatus === 'processing') && (
        <div className="text-center">
          <div className="border border-gray-200 rounded-lg p-8">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              {uploadStatus === 'uploading' ? 'Uploading Resume...' : 'Processing Resume...'}
            </h3>
            <p className="text-gray-600 mb-4">
              {uploadStatus === 'uploading' 
                ? 'Please wait while we upload your resume.' 
                : 'We\'re extracting and organizing your information.'
              }
            </p>
            
            {/* Progress bar */}
            <div className="w-full bg-gray-200 rounded-full h-2 mb-4">
              <div
                className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${uploadProgress}%` }}
              />
            </div>
            
            <p className="text-sm text-gray-500">
              {uploadProgress}% complete
            </p>
          </div>
        </div>
      )}

      {uploadStatus === 'success' && (
        <div className="text-center">
          <div className="border border-green-200 bg-green-50 rounded-lg p-8">
            <CheckCircleIcon className="h-16 w-16 text-green-500 mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Profile Created Successfully!
            </h3>
            <p className="text-gray-600 mb-4">
              Your resume has been processed and your profile has been populated with the extracted information.
            </p>
            <p className="text-sm text-gray-500">
              Redirecting to your profile...
            </p>
          </div>
        </div>
      )}

      {uploadStatus === 'error' && (
        <div className="text-center">
          <div className="border border-red-200 bg-red-50 rounded-lg p-8">
            <ExclamationCircleIcon className="h-16 w-16 text-red-500 mx-auto mb-4" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Upload Failed
            </h3>
            <p className="text-red-600 mb-4">
              {errorMessage}
            </p>
            <div className="space-x-4">
              <Button onClick={resetUpload} variant="outline">
                Try Again
              </Button>
              <Button onClick={() => window.location.href = '/profile/setup'} variant="outline">
                Create Manually Instead
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}