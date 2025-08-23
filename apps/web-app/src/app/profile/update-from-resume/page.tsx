"use client";

import { useRouter } from "next/navigation";
import Link from "next/link";
import { Button } from "@agentic-applications/ui";
import { 
  ArrowLeftIcon,
  DocumentPlusIcon,
} from "@heroicons/react/24/outline";
import ResumeUpload from "../_components/ResumeUpload";

export default function UpdateFromResumePage() {
  const router = useRouter();

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-2xl mx-auto px-4">
        {/* Header */}
        <div className="mb-8">
          <Link href="/profile">
            <Button variant="outline" className="flex items-center mb-4">
              <ArrowLeftIcon className="w-4 h-4 mr-2" />
              Back to Profile
            </Button>
          </Link>
          
          <div className="text-center">
            <DocumentPlusIcon className="h-16 w-16 text-blue-600 mx-auto mb-4" />
            <h1 className="text-3xl font-bold text-gray-900 mb-2">Update Your Profile</h1>
            <p className="text-lg text-gray-600">
              Upload a new resume to update your profile information automatically
            </p>
          </div>
        </div>
        
        {/* Upload Component */}
        <div className="bg-white rounded-lg shadow-sm p-6">
          <div className="mb-6 p-4 bg-blue-50 rounded-lg border border-blue-200">
            <div className="flex items-start">
              <div className="flex-shrink-0">
                <DocumentPlusIcon className="h-5 w-5 text-blue-500 mt-0.5" />
              </div>
              <div className="ml-3">
                <h3 className="text-sm font-medium text-blue-800">
                  How this works
                </h3>
                <p className="mt-1 text-sm text-blue-700">
                  We'll extract information from your new resume and update your existing profile. 
                  Your current data will be replaced with the new information from the resume.
                </p>
              </div>
            </div>
          </div>
          
          <ResumeUpload 
            onSuccess={() => {
              // Show success message and redirect to profile
              setTimeout(() => {
                router.push('/profile');
              }, 2000);
            }}
            onError={(error) => {
              console.error('Resume update error:', error);
            }}
          />
        </div>
      </div>
    </div>
  );
}