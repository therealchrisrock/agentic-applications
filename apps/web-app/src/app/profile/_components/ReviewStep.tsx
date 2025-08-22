"use client";

/* eslint-disable @typescript-eslint/no-explicit-any */
/* eslint-disable @typescript-eslint/no-unsafe-assignment */
/* eslint-disable @typescript-eslint/no-unsafe-member-access */
/* eslint-disable @typescript-eslint/no-unsafe-call */
/* eslint-disable @typescript-eslint/prefer-nullish-coalescing */

import { Button } from "@agentic-applications/ui";
import { CheckCircleIcon, XCircleIcon } from "@heroicons/react/24/outline";

import { type ProfileStepProps } from "../types";

export function ReviewStep({ data, onPrevious }: ProfileStepProps) {
  const { personalInfo, education, workExperience, skills, certifications } = data;

  const calculateCompletionPercentage = () => {
    let totalFields = 0;
    let filledFields = 0;

    // Personal info fields (weight: 40%)
    const personalFields = [
      personalInfo.fullName,
      personalInfo.email,
      personalInfo.phoneNumber,
      personalInfo.location,
      personalInfo.website,
      personalInfo.linkedin,
      personalInfo.github,
      personalInfo.summary,
    ];

    personalFields.forEach(field => {
      totalFields += 5;
      if (field && field.trim() !== '') {
        filledFields += 5;
      }
    });

    // Education (weight: 20%)
    totalFields += 20;
    if (education.length > 0) {
      filledFields += 20;
    }

    // Work experience (weight: 20%)
    totalFields += 20;
    if (workExperience.length > 0) {
      filledFields += 20;
    }

    // Skills (weight: 15%)
    totalFields += 15;
    if (skills.length > 0) {
      filledFields += 15;
    }

    // Certifications (weight: 5%)
    totalFields += 5;
    if (certifications.length > 0) {
      filledFields += 5;
    }

    return Math.round((filledFields / totalFields) * 100);
  };

  const completionPercentage = calculateCompletionPercentage();

  const sections = [
    {
      title: "Personal Information",
      items: [
        { label: "Full Name", value: personalInfo.fullName },
        { label: "Email", value: personalInfo.email },
        { label: "Phone", value: personalInfo.phoneNumber },
        { label: "Location", value: personalInfo.location },
        { label: "Website", value: personalInfo.website },
        { label: "LinkedIn", value: personalInfo.linkedin },
        { label: "GitHub", value: personalInfo.github },
        { label: "Summary", value: personalInfo.summary, multiline: true },
      ],
    },
    {
      title: "Education",
      items: education.map((edu: any, index: number) => ({
        label: `Education ${index + 1}`,
        value: edu.institution ? `${edu.degree || 'Degree'} at ${edu.institution}` : null,
        details: edu.fieldOfStudy ? `Field: ${edu.fieldOfStudy}` : null,
      })),
    },
    {
      title: "Work Experience",
      items: workExperience.map((work: any, index: number) => ({
        label: `Experience ${index + 1}`,
        value: work.company ? `${work.position} at ${work.company}` : null,
        details: work.location ? `Location: ${work.location}` : null,
      })),
    },
    {
      title: "Skills",
      items: skills.length > 0 ? [{
        label: `Skills (${skills.length})`,
        value: skills.map((skill: any) => skill.name).join(', '),
      }] : [],
    },
    {
      title: "Certifications",
      items: certifications.map((cert: any, index: number) => ({
        label: `Certification ${index + 1}`,
        value: cert.name ? `${cert.name} by ${cert.issuer}` : null,
      })),
    },
  ];

  return (
    <div className="space-y-6">
      {/* Completion Status */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-medium text-blue-900">Profile Completion</h3>
          <span className="text-2xl font-bold text-blue-600">{completionPercentage}%</span>
        </div>
        <div className="w-full bg-blue-200 rounded-full h-3">
          <div
            className="bg-blue-600 h-3 rounded-full transition-all duration-300"
            style={{ width: `${completionPercentage}%` }}
          />
        </div>
        <p className="mt-3 text-sm text-blue-700">
          {completionPercentage >= 80 
            ? "Great! Your profile is well-completed and ready for resume generation."
            : "Consider adding more information to improve your profile completeness and resume quality."
          }
        </p>
      </div>

      {/* Profile Review */}
      <div className="space-y-6">
        <h2 className="text-xl font-semibold text-gray-900">Profile Review</h2>
        
        {sections.map((section) => (
          <div key={section.title} className="border rounded-lg p-6">
            <h3 className="text-lg font-medium text-gray-900 mb-4">{section.title}</h3>
            
            {section.items.length === 0 ? (
              <div className="flex items-center text-gray-500">
                <XCircleIcon className="w-5 h-5 mr-2 text-red-400" />
                No {section.title.toLowerCase()} added
              </div>
            ) : (
              <div className="space-y-3">
                {section.items.map((item: any, index: number) => (
                  <div key={index} className="flex items-start">
                    {item.value ? (
                      <CheckCircleIcon className="w-5 h-5 mr-3 text-green-500 flex-shrink-0 mt-0.5" />
                    ) : (
                      <XCircleIcon className="w-5 h-5 mr-3 text-red-400 flex-shrink-0 mt-0.5" />
                    )}
                    <div className="flex-1">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-medium text-gray-700">{item.label}:</span>
                      </div>
                      {item.value ? (
                        <div>
                          <p className={`text-sm text-gray-900 ${item.multiline ? 'mt-1' : ''}`}>
                            {item.value}
                          </p>
                          {item.details && (
                            <p className="text-xs text-gray-500 mt-1">{item.details}</p>
                          )}
                        </div>
                      ) : (
                        <p className="text-sm text-gray-400 italic">Not provided</p>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Tips */}
      <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-6">
        <h3 className="text-lg font-medium text-yellow-800 mb-3">💡 Tips for a Better Profile</h3>
        <ul className="text-sm text-yellow-700 space-y-2">
          <li>• Add a compelling professional summary to make a great first impression</li>
          <li>• Include quantifiable achievements in your work experience</li>
          <li>• List both technical and soft skills relevant to your target roles</li>
          <li>• Keep your information current and accurate</li>
          <li>• Add relevant certifications to stand out from other candidates</li>
        </ul>
      </div>

      <div className="flex justify-between">
        <Button type="button" variant="outline" onClick={onPrevious}>
          Previous
        </Button>
        <div className="text-sm text-gray-600">
          Click "Complete Setup" above to finish creating your profile
        </div>
      </div>
    </div>
  );
}