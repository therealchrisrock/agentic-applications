"use client";

/* eslint-disable @typescript-eslint/no-explicit-any */
 
/* eslint-disable @typescript-eslint/no-unsafe-member-access */

import { useRouter } from "next/navigation";
import Link from "next/link";
import { api } from "~/trpc/react";
import { Button } from "@agentic-applications/ui";
import { 
  PlusIcon, 
  PencilIcon, 
  UserCircleIcon,
  AcademicCapIcon,
  BriefcaseIcon,
  StarIcon,
  DocumentCheckIcon,
  DocumentPlusIcon,
} from "@heroicons/react/24/outline";
import ResumeUpload from "./_components/ResumeUpload";
import SavedResumes from "./_components/SavedResumes";

// Utility function to format dates
const formatDate = (date: any): string => {
  if (!date) return '';
  if (typeof date === 'string') {
    if (date.trim() === '') return '';
    return date;
  }
  if (date instanceof Date) {
    return date.toLocaleDateString('en-US', { 
      year: 'numeric', 
      month: 'short' 
    });
  }
  return String(date);
};

export default function ProfilePage() {
  const router = useRouter();
  const { data: profile, isLoading, error, refetch } = api.profile.get.useQuery();

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading your profile...</p>
        </div>
      </div>
    );
  }

  if (error || !profile) {
    return (
      <div className="min-h-screen bg-gray-50 py-8">
        <div className="max-w-2xl mx-auto px-4">
          <div className="text-center mb-8">
            <UserCircleIcon className="h-24 w-24 text-gray-400 mx-auto mb-4" />
            <h1 className="text-3xl font-bold text-gray-900 mb-2">Welcome to Your Profile</h1>
            <p className="text-lg text-gray-600">
              Let's get your profile set up. Choose how you'd like to get started:
            </p>
          </div>
          
          <div className="bg-white rounded-lg shadow-sm p-6">
            <ResumeUpload 
              onSuccess={() => {
                // Refetch profile data and redirect
                refetch();
                router.push('/profile');
              }}
              onError={(error) => {
                console.error('Resume upload error:', error);
              }}
            />
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-6xl mx-auto px-4">
        {/* Header */}
        <div className="bg-white rounded-lg shadow-sm p-6 mb-8">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                {profile.fullName || "Your Profile"}
              </h1>
              <p className="text-gray-600">{profile.email}</p>
              {profile.location && (
                <p className="text-gray-500">{profile.location}</p>
              )}
            </div>
            <div className="text-right">
              <div className="flex items-center mb-2">
                <span className="text-2xl font-bold text-blue-600">
                  {profile.completionPercentage}%
                </span>
                <span className="text-gray-600 ml-2">Complete</span>
              </div>
              <div className="w-32 bg-gray-200 rounded-full h-2">
                <div
                  className="bg-blue-600 h-2 rounded-full"
                  style={{ width: `${profile.completionPercentage}%` }}
                />
              </div>
            </div>
          </div>
          
          {profile.summary && (
            <div className="mt-4 p-4 bg-gray-50 rounded-lg">
              <p className="text-gray-700">{profile.summary}</p>
            </div>
          )}

          <div className="mt-6 flex flex-wrap gap-3">
            <Link href="/profile/edit">
              <Button variant="outline" className="flex items-center">
                <PencilIcon className="w-4 h-4 mr-2" />
                Edit Profile
              </Button>
            </Link>
            <Link href="/profile/update-from-resume">
              <Button variant="outline" className="flex items-center">
                <DocumentPlusIcon className="w-4 h-4 mr-2" />
                Update from Resume
              </Button>
            </Link>
            <Button className="flex items-center">
              <DocumentCheckIcon className="w-4 h-4 mr-2" />
              Generate Resume
            </Button>
          </div>
        </div>

        {/* Profile Sections */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Education Section */}
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center">
                <AcademicCapIcon className="w-6 h-6 text-blue-600 mr-2" />
                <h2 className="text-xl font-semibold text-gray-900">Education</h2>
              </div>
              <Link href="/profile/edit?section=education">
                <Button variant="outline" size="sm">
                  <PencilIcon className="w-4 h-4" />
                </Button>
              </Link>
            </div>

            {profile.education && profile.education.length > 0 ? (
              <div className="space-y-4">
                {profile.education.map((edu: any, index: number) => (
                  <div key={index} className="border-l-4 border-blue-200 pl-4">
                    <h3 className="font-medium text-gray-900">{edu.institution}</h3>
                    {edu.degree && (
                      <p className="text-gray-700">{edu.degree}</p>
                    )}
                    {edu.fieldOfStudy && (
                      <p className="text-gray-600">Field: {edu.fieldOfStudy}</p>
                    )}
                    {(edu.startDate || edu.endDate) && (
                      <p className="text-sm text-gray-500">
                        {formatDate(edu.startDate)} - {edu.isCurrent ? "Present" : formatDate(edu.endDate)}
                      </p>
                    )}
                    {edu.gpa && (
                      <p className="text-sm text-gray-500">GPA: {edu.gpa}</p>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8">
                <AcademicCapIcon className="w-12 h-12 text-gray-400 mx-auto mb-2" />
                <p className="text-gray-500">No education added yet</p>
                <Link href="/profile/edit?section=education">
                  <Button variant="outline" size="sm" className="mt-2">
                    Add Education
                  </Button>
                </Link>
              </div>
            )}
          </div>

          {/* Work Experience Section */}
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center">
                <BriefcaseIcon className="w-6 h-6 text-blue-600 mr-2" />
                <h2 className="text-xl font-semibold text-gray-900">Work Experience</h2>
              </div>
              <Link href="/profile/edit?section=work">
                <Button variant="outline" size="sm">
                  <PencilIcon className="w-4 h-4" />
                </Button>
              </Link>
            </div>

            {profile.workExperience && profile.workExperience.length > 0 ? (
              <div className="space-y-4">
                {profile.workExperience.map((work: any, index: number) => (
                  <div key={index} className="border-l-4 border-green-200 pl-4">
                    <h3 className="font-medium text-gray-900">{work.position}</h3>
                    <p className="text-gray-700">{work.company}</p>
                    {work.location && (
                      <p className="text-gray-600">{work.location}</p>
                    )}
                    {(work.startDate || work.endDate) && (
                      <p className="text-sm text-gray-500">
                        {formatDate(work.startDate)} - {work.isCurrent ? "Present" : formatDate(work.endDate)}
                      </p>
                    )}
                    {work.description && (
                      <p className="text-sm text-gray-600 mt-2">{work.description}</p>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8">
                <BriefcaseIcon className="w-12 h-12 text-gray-400 mx-auto mb-2" />
                <p className="text-gray-500">No work experience added yet</p>
                <Link href="/profile/edit?section=work">
                  <Button variant="outline" size="sm" className="mt-2">
                    Add Work Experience
                  </Button>
                </Link>
              </div>
            )}
          </div>

          {/* Skills Section */}
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center">
                <StarIcon className="w-6 h-6 text-blue-600 mr-2" />
                <h2 className="text-xl font-semibold text-gray-900">Skills</h2>
              </div>
              <Link href="/profile/edit?section=skills">
                <Button variant="outline" size="sm">
                  <PencilIcon className="w-4 h-4" />
                </Button>
              </Link>
            </div>

            {profile.skills && profile.skills.length > 0 ? (
              <div className="space-y-4">
                {['technical', 'soft', 'language'].map((category) => {
                  const categorySkills = profile.skills.filter((skill: any) => skill.category === category);
                  if (categorySkills.length === 0) return null;
                  
                  return (
                    <div key={category}>
                      <h4 className="font-medium text-gray-900 capitalize mb-2">
                        {category} Skills
                      </h4>
                      <div className="flex flex-wrap gap-2">
                        {categorySkills.map((skill: any, index: number) => (
                          <span
                            key={index}
                            className="inline-flex items-center px-3 py-1 rounded-full text-sm bg-blue-100 text-blue-800"
                          >
                            {skill.name}
                            {skill.level && (
                              <span className="ml-1 text-xs text-blue-600">
                                ({skill.level})
                              </span>
                            )}
                          </span>
                        ))}
                      </div>
                    </div>
                  );
                })}
              </div>
            ) : (
              <div className="text-center py-8">
                <StarIcon className="w-12 h-12 text-gray-400 mx-auto mb-2" />
                <p className="text-gray-500">No skills added yet</p>
                <Link href="/profile/edit?section=skills">
                  <Button variant="outline" size="sm" className="mt-2">
                    Add Skills
                  </Button>
                </Link>
              </div>
            )}
          </div>

          {/* Certifications Section */}
          <div className="bg-white rounded-lg shadow-sm p-6">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center">
                <DocumentCheckIcon className="w-6 h-6 text-blue-600 mr-2" />
                <h2 className="text-xl font-semibold text-gray-900">Certifications</h2>
              </div>
              <Link href="/profile/edit?section=certifications">
                <Button variant="outline" size="sm">
                  <PencilIcon className="w-4 h-4" />
                </Button>
              </Link>
            </div>

            {profile.certifications && profile.certifications.length > 0 ? (
              <div className="space-y-4">
                {profile.certifications.map((cert: any, index: number) => (
                  <div key={index} className="border-l-4 border-purple-200 pl-4">
                    <h3 className="font-medium text-gray-900">{cert.name}</h3>
                    <p className="text-gray-700">{cert.issuer}</p>
                    {(cert.issueDate || cert.expirationDate) && (
                      <p className="text-sm text-gray-500">
                        {formatDate(cert.issueDate)} 
                        {cert.expirationDate && ` - ${formatDate(cert.expirationDate)}`}
                      </p>
                    )}
                    {cert.credentialId && (
                      <p className="text-xs text-gray-500">ID: {cert.credentialId}</p>
                    )}
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8">
                <DocumentCheckIcon className="w-12 h-12 text-gray-400 mx-auto mb-2" />
                <p className="text-gray-500">No certifications added yet</p>
                <Link href="/profile/edit?section=certifications">
                  <Button variant="outline" size="sm" className="mt-2">
                    Add Certifications
                  </Button>
                </Link>
              </div>
            )}
          </div>
        </div>

        {/* Saved Resumes Section */}
        <div className="mt-8">
          <SavedResumes />
        </div>
      </div>
    </div>
  );
}