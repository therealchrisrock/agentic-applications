"use client";

/* eslint-disable @typescript-eslint/no-explicit-any */
/* eslint-disable @typescript-eslint/no-unsafe-assignment */
/* eslint-disable @typescript-eslint/no-unsafe-member-access */
/* eslint-disable @typescript-eslint/no-unsafe-call */
/* eslint-disable @typescript-eslint/prefer-nullish-coalescing */

import { useState, useEffect } from "react";
import { Button } from "@agentic-applications/ui";
import { PlusIcon, TrashIcon } from "@heroicons/react/24/outline";

import { type ProfileStepProps } from "../types";

interface WorkExperienceEntry {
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

export function WorkExperienceStep({ data, updateData, onNext, onPrevious }: ProfileStepProps) {
  const [workExperience, setWorkExperience] = useState<WorkExperienceEntry[]>(data.workExperience || []);

  useEffect(() => {
    updateData('workExperience', workExperience);
  }, [workExperience, updateData]);

  const addWorkExperience = () => {
    const newWork: WorkExperienceEntry = {
      id: Date.now().toString(),
      company: "",
      position: "",
      location: "",
      startDate: "",
      endDate: "",
      isCurrent: false,
      description: "",
      achievements: "",
    };
    setWorkExperience([...workExperience, newWork]);
  };

  const removeWorkExperience = (id: string) => {
    setWorkExperience(workExperience.filter(work => work.id !== id));
  };

  const updateWorkExperience = (id: string, field: keyof WorkExperienceEntry, value: any) => {
    setWorkExperience(workExperience.map(work => 
      work.id === id ? { ...work, [field]: value } : work
    ));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onNext();
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div className="flex justify-between items-center">
        <p className="text-gray-600">
          Add your work experience. Include internships, part-time jobs, and volunteer work.
        </p>
        <Button
          type="button"
          variant="outline"
          onClick={addWorkExperience}
          className="flex items-center"
        >
          <PlusIcon className="w-4 h-4 mr-2" />
          Add Experience
        </Button>
      </div>

      {workExperience.length === 0 ? (
        <div className="text-center py-12 bg-gray-50 rounded-lg">
          <p className="text-gray-500 mb-4">No work experience entries yet</p>
          <Button type="button" onClick={addWorkExperience}>
            Add Your First Work Experience
          </Button>
        </div>
      ) : (
        <div className="space-y-6">
          {workExperience.map((work, index) => (
            <div key={work.id} className="border rounded-lg p-6 bg-gray-50">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-lg font-medium text-gray-900">
                  Experience {index + 1}
                </h3>
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={() => removeWorkExperience(work.id)}
                  className="text-red-600 hover:text-red-700"
                >
                  <TrashIcon className="w-4 h-4" />
                </Button>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Company *
                  </label>
                  <input
                    type="text"
                    value={work.company}
                    onChange={(e) => updateWorkExperience(work.id, 'company', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Position *
                  </label>
                  <input
                    type="text"
                    value={work.position}
                    onChange={(e) => updateWorkExperience(work.id, 'position', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Location
                  </label>
                  <input
                    type="text"
                    value={work.location}
                    onChange={(e) => updateWorkExperience(work.id, 'location', e.target.value)}
                    placeholder="City, State/Country or Remote"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Start Date
                  </label>
                  <input
                    type="month"
                    value={work.startDate}
                    onChange={(e) => updateWorkExperience(work.id, 'startDate', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    End Date
                  </label>
                  <input
                    type="month"
                    value={work.endDate}
                    onChange={(e) => updateWorkExperience(work.id, 'endDate', e.target.value)}
                    disabled={work.isCurrent}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100"
                  />
                </div>
              </div>

              <div className="mt-4">
                <label className="flex items-center">
                  <input
                    type="checkbox"
                    checked={work.isCurrent}
                    onChange={(e) => updateWorkExperience(work.id, 'isCurrent', e.target.checked)}
                    className="h-4 w-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                  />
                  <span className="ml-2 text-sm text-gray-700">
                    I currently work here
                  </span>
                </label>
              </div>

              <div className="mt-4">
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Job Description
                </label>
                <textarea
                  rows={3}
                  value={work.description}
                  onChange={(e) => updateWorkExperience(work.id, 'description', e.target.value)}
                  placeholder="Describe your role, responsibilities, and what you accomplished..."
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>

              <div className="mt-4">
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Key Achievements (optional)
                </label>
                <textarea
                  rows={3}
                  value={work.achievements}
                  onChange={(e) => updateWorkExperience(work.id, 'achievements', e.target.value)}
                  placeholder="List specific achievements, metrics, awards, or recognition..."
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
              </div>
            </div>
          ))}
        </div>
      )}

      <div className="flex justify-between">
        <Button type="button" variant="outline" onClick={onPrevious}>
          Previous
        </Button>
        <Button type="submit">
          Continue to Skills
        </Button>
      </div>
    </form>
  );
}