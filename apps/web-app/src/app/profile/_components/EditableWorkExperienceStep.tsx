"use client";

import { useState } from "react";
import { Button } from "@agentic-applications/ui";
import { PlusIcon, TrashIcon, CheckIcon } from "@heroicons/react/24/outline";
import { api } from "~/trpc/react";
import { type WorkExperienceData } from "../types";

interface EditableWorkExperienceStepProps {
  workExperience: WorkExperienceData[];
  onUpdate: () => void;
}

export function EditableWorkExperienceStep({ workExperience, onUpdate }: EditableWorkExperienceStepProps) {
  const [localWorkExperience, setLocalWorkExperience] = useState<WorkExperienceData[]>(workExperience);
  const [isEditing, setIsEditing] = useState<Record<string, boolean>>({});

  const addWorkExperience = api.profile.addWorkExperience.useMutation({
    onSuccess: () => {
      onUpdate();
      setIsEditing({});
    },
  });

  const updateWorkExperience = api.profile.updateWorkExperience.useMutation({
    onSuccess: () => {
      onUpdate();
      setIsEditing({});
    },
  });

  const deleteWorkExperience = api.profile.deleteWorkExperience.useMutation({
    onSuccess: () => {
      onUpdate();
      setIsEditing({});
    },
  });

  const handleAdd = () => {
    const newWork: WorkExperienceData = {
      id: `new-${Date.now()}`,
      company: "",
      position: "",
      location: "",
      startDate: "",
      endDate: "",
      isCurrent: false,
      description: "",
      achievements: "",
    };
    setLocalWorkExperience([...localWorkExperience, newWork]);
    setIsEditing({ ...isEditing, [newWork.id]: true });
  };

  const handleUpdate = (id: string, field: keyof WorkExperienceData, value: string | boolean) => {
    setLocalWorkExperience(localWorkExperience.map(work => 
      work.id === id ? { ...work, [field]: value } : work
    ));
  };

  const handleSave = async (workData: WorkExperienceData) => {
    try {
      const dataToSave = {
        company: workData.company,
        position: workData.position,
        location: workData.location || undefined,
        startDate: workData.startDate ? new Date(workData.startDate) : undefined,
        endDate: workData.endDate ? new Date(workData.endDate) : undefined,
        isCurrent: workData.isCurrent,
        description: workData.description || undefined,
        achievements: workData.achievements || undefined,
      };

      if (workData.id.startsWith('new-')) {
        await addWorkExperience.mutateAsync(dataToSave);
      } else {
        await updateWorkExperience.mutateAsync({
          id: workData.id,
          ...dataToSave,
        });
      }
    } catch (error) {
      console.error('Failed to save work experience:', error);
    }
  };

  const handleDelete = async (id: string) => {
    if (id.startsWith('new-')) {
      setLocalWorkExperience(localWorkExperience.filter(work => work.id !== id));
      const newIsEditing = { ...isEditing };
      delete newIsEditing[id];
      setIsEditing(newIsEditing);
    } else {
      await deleteWorkExperience.mutateAsync({ id });
    }
  };

  const handleEdit = (id: string) => {
    setIsEditing({ ...isEditing, [id]: true });
  };

  const handleCancel = (id: string) => {
    if (id.startsWith('new-')) {
      setLocalWorkExperience(localWorkExperience.filter(work => work.id !== id));
    } else {
      // Reset to original data
      const originalWork = workExperience.find(work => work.id === id);
      if (originalWork) {
        setLocalWorkExperience(localWorkExperience.map(work => 
          work.id === id ? originalWork : work
        ));
      }
    }
    const newIsEditing = { ...isEditing };
    delete newIsEditing[id];
    setIsEditing(newIsEditing);
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <p className="text-gray-600">
          Manage your work experience. Click "Edit" to modify existing entries or add new ones.
        </p>
        <Button
          type="button"
          variant="outline"
          onClick={handleAdd}
          className="flex items-center"
        >
          <PlusIcon className="w-4 h-4 mr-2" />
          Add Experience
        </Button>
      </div>

      {localWorkExperience.length === 0 ? (
        <div className="text-center py-12 bg-gray-50 rounded-lg">
          <p className="text-gray-500 mb-4">No work experience entries yet</p>
          <Button type="button" onClick={handleAdd}>
            Add Your First Work Experience
          </Button>
        </div>
      ) : (
        <div className="space-y-6">
          {localWorkExperience.map((work, index) => (
            <div key={work.id} className="border rounded-lg p-6 bg-gray-50">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-lg font-medium text-gray-900">
                  Experience {index + 1}
                </h3>
                <div className="flex items-center space-x-2">
                  {!isEditing[work.id] ? (
                    <>
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        onClick={() => handleEdit(work.id)}
                      >
                        Edit
                      </Button>
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        onClick={() => handleDelete(work.id)}
                        className="text-red-600 hover:text-red-700"
                      >
                        <TrashIcon className="w-4 h-4" />
                      </Button>
                    </>
                  ) : (
                    <>
                      <Button
                        type="button"
                        size="sm"
                        onClick={() => handleSave(work)}
                        disabled={!work.company || !work.position || addWorkExperience.isPending || updateWorkExperience.isPending}
                      >
                        <CheckIcon className="w-4 h-4 mr-2" />
                        Save
                      </Button>
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        onClick={() => handleCancel(work.id)}
                      >
                        Cancel
                      </Button>
                    </>
                  )}
                </div>
              </div>

              {isEditing[work.id] ? (
                <div className="space-y-4">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Company *
                      </label>
                      <input
                        type="text"
                        value={work.company}
                        onChange={(e) => handleUpdate(work.id, 'company', e.target.value)}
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
                        onChange={(e) => handleUpdate(work.id, 'position', e.target.value)}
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
                        onChange={(e) => handleUpdate(work.id, 'location', e.target.value)}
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
                        onChange={(e) => handleUpdate(work.id, 'startDate', e.target.value)}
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
                        onChange={(e) => handleUpdate(work.id, 'endDate', e.target.value)}
                        disabled={work.isCurrent}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100"
                      />
                    </div>
                  </div>

                  <div>
                    <label className="flex items-center">
                      <input
                        type="checkbox"
                        checked={work.isCurrent}
                        onChange={(e) => handleUpdate(work.id, 'isCurrent', e.target.checked)}
                        className="h-4 w-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                      />
                      <span className="ml-2 text-sm text-gray-700">
                        I currently work here
                      </span>
                    </label>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Job Description
                    </label>
                    <textarea
                      rows={3}
                      value={work.description}
                      onChange={(e) => handleUpdate(work.id, 'description', e.target.value)}
                      placeholder="Describe your role, responsibilities, and what you accomplished..."
                      className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Key Achievements (optional)
                    </label>
                    <textarea
                      rows={3}
                      value={work.achievements}
                      onChange={(e) => handleUpdate(work.id, 'achievements', e.target.value)}
                      placeholder="List specific achievements, metrics, awards, or recognition..."
                      className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                  </div>
                </div>
              ) : (
                <div className="space-y-2">
                  <div className="text-lg font-semibold">{work.position}</div>
                  <div className="text-gray-700 font-medium">{work.company}</div>
                  {work.location && (
                    <div className="text-gray-600">{work.location}</div>
                  )}
                  {(work.startDate || work.endDate) && (
                    <div className="text-gray-600">
                      {work.startDate} - {work.isCurrent ? 'Present' : (work.endDate || 'Not specified')}
                    </div>
                  )}
                  {work.description && (
                    <div className="text-gray-700 mt-2">{work.description}</div>
                  )}
                  {work.achievements && (
                    <div className="text-gray-700 mt-2">
                      <strong>Key Achievements:</strong> {work.achievements}
                    </div>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}