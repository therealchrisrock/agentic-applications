"use client";

import { useState } from "react";
import { Button } from "@agentic-applications/ui";
import { PlusIcon, TrashIcon, CheckIcon } from "@heroicons/react/24/outline";
import { api } from "~/trpc/react";
import { type EducationData } from "../types";

interface EditableEducationStepProps {
  education: EducationData[];
  onUpdate: () => void;
}

export function EditableEducationStep({ education, onUpdate }: EditableEducationStepProps) {
  const [localEducation, setLocalEducation] = useState<EducationData[]>(education);
  const [isEditing, setIsEditing] = useState<Record<string, boolean>>({});

  const addEducation = api.profile.addEducation.useMutation({
    onSuccess: () => {
      onUpdate();
      setIsEditing({});
    },
  });

  const updateEducation = api.profile.updateEducation.useMutation({
    onSuccess: () => {
      onUpdate();
      setIsEditing({});
    },
  });

  const deleteEducation = api.profile.deleteEducation.useMutation({
    onSuccess: () => {
      onUpdate();
      setIsEditing({});
    },
  });

  const handleAdd = () => {
    const newEducation: EducationData = {
      id: `new-${Date.now()}`,
      institution: "",
      degree: "",
      fieldOfStudy: "",
      startDate: "",
      endDate: "",
      isCurrent: false,
      description: "",
      gpa: "",
    };
    setLocalEducation([...localEducation, newEducation]);
    setIsEditing({ ...isEditing, [newEducation.id]: true });
  };

  const handleUpdate = (id: string, field: keyof EducationData, value: string | boolean) => {
    setLocalEducation(localEducation.map(edu => 
      edu.id === id ? { ...edu, [field]: value } : edu
    ));
  };

  const handleSave = async (eduData: EducationData) => {
    try {
      const dataToSave = {
        institution: eduData.institution,
        degree: eduData.degree || undefined,
        fieldOfStudy: eduData.fieldOfStudy || undefined,
        startDate: eduData.startDate ? new Date(eduData.startDate) : undefined,
        endDate: eduData.endDate ? new Date(eduData.endDate) : undefined,
        isCurrent: eduData.isCurrent,
        description: eduData.description || undefined,
        gpa: eduData.gpa || undefined,
      };

      if (eduData.id.startsWith('new-')) {
        await addEducation.mutateAsync(dataToSave);
      } else {
        await updateEducation.mutateAsync({
          id: eduData.id,
          ...dataToSave,
        });
      }
    } catch (error) {
      console.error('Failed to save education:', error);
    }
  };

  const handleDelete = async (id: string) => {
    if (id.startsWith('new-')) {
      setLocalEducation(localEducation.filter(edu => edu.id !== id));
      const newIsEditing = { ...isEditing };
      delete newIsEditing[id];
      setIsEditing(newIsEditing);
    } else {
      await deleteEducation.mutateAsync({ id });
    }
  };

  const handleEdit = (id: string) => {
    setIsEditing({ ...isEditing, [id]: true });
  };

  const handleCancel = (id: string) => {
    if (id.startsWith('new-')) {
      setLocalEducation(localEducation.filter(edu => edu.id !== id));
    } else {
      // Reset to original data
      const originalEdu = education.find(edu => edu.id === id);
      if (originalEdu) {
        setLocalEducation(localEducation.map(edu => 
          edu.id === id ? originalEdu : edu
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
          Manage your educational background. Click "Edit" to modify existing entries or add new ones.
        </p>
        <Button
          type="button"
          variant="outline"
          onClick={handleAdd}
          className="flex items-center"
        >
          <PlusIcon className="w-4 h-4 mr-2" />
          Add Education
        </Button>
      </div>

      {localEducation.length === 0 ? (
        <div className="text-center py-12 bg-gray-50 rounded-lg">
          <p className="text-gray-500 mb-4">No education entries yet</p>
          <Button type="button" onClick={handleAdd}>
            Add Your First Education Entry
          </Button>
        </div>
      ) : (
        <div className="space-y-6">
          {localEducation.map((edu, index) => (
            <div key={edu.id} className="border rounded-lg p-6 bg-gray-50">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-lg font-medium text-gray-900">
                  Education {index + 1}
                </h3>
                <div className="flex items-center space-x-2">
                  {!isEditing[edu.id] ? (
                    <>
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        onClick={() => handleEdit(edu.id)}
                      >
                        Edit
                      </Button>
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        onClick={() => handleDelete(edu.id)}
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
                        onClick={() => handleSave(edu)}
                        disabled={!edu.institution || addEducation.isPending || updateEducation.isPending}
                      >
                        <CheckIcon className="w-4 h-4 mr-2" />
                        Save
                      </Button>
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        onClick={() => handleCancel(edu.id)}
                      >
                        Cancel
                      </Button>
                    </>
                  )}
                </div>
              </div>

              {isEditing[edu.id] ? (
                <div className="space-y-4">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Institution *
                      </label>
                      <input
                        type="text"
                        value={edu.institution}
                        onChange={(e) => handleUpdate(edu.id, 'institution', e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        required
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Degree
                      </label>
                      <input
                        type="text"
                        value={edu.degree}
                        onChange={(e) => handleUpdate(edu.id, 'degree', e.target.value)}
                        placeholder="e.g., Bachelor of Science, Master's, PhD"
                        className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Field of Study
                      </label>
                      <input
                        type="text"
                        value={edu.fieldOfStudy}
                        onChange={(e) => handleUpdate(edu.id, 'fieldOfStudy', e.target.value)}
                        placeholder="e.g., Computer Science, Business Administration"
                        className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        GPA (optional)
                      </label>
                      <input
                        type="text"
                        value={edu.gpa}
                        onChange={(e) => handleUpdate(edu.id, 'gpa', e.target.value)}
                        placeholder="e.g., 3.8/4.0"
                        className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Start Date
                      </label>
                      <input
                        type="month"
                        value={edu.startDate}
                        onChange={(e) => handleUpdate(edu.id, 'startDate', e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        End Date
                      </label>
                      <input
                        type="month"
                        value={edu.endDate}
                        onChange={(e) => handleUpdate(edu.id, 'endDate', e.target.value)}
                        disabled={edu.isCurrent}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent disabled:bg-gray-100"
                      />
                    </div>
                  </div>

                  <div>
                    <label className="flex items-center">
                      <input
                        type="checkbox"
                        checked={edu.isCurrent}
                        onChange={(e) => handleUpdate(edu.id, 'isCurrent', e.target.checked)}
                        className="h-4 w-4 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
                      />
                      <span className="ml-2 text-sm text-gray-700">
                        I am currently studying here
                      </span>
                    </label>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      Description (optional)
                    </label>
                    <textarea
                      rows={3}
                      value={edu.description}
                      onChange={(e) => handleUpdate(edu.id, 'description', e.target.value)}
                      placeholder="Describe your studies, achievements, relevant coursework, etc."
                      className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                  </div>
                </div>
              ) : (
                <div className="space-y-2">
                  <div className="text-lg font-semibold">{edu.institution}</div>
                  {(edu.degree || edu.fieldOfStudy) && (
                    <div className="text-gray-700">
                      {edu.degree} {edu.fieldOfStudy && (edu.degree ? `in ${edu.fieldOfStudy}` : edu.fieldOfStudy)}
                    </div>
                  )}
                  {(edu.startDate || edu.endDate) && (
                    <div className="text-gray-600">
                      {edu.startDate} - {edu.isCurrent ? 'Present' : (edu.endDate || 'Not specified')}
                    </div>
                  )}
                  {edu.gpa && (
                    <div className="text-gray-600">GPA: {edu.gpa}</div>
                  )}
                  {edu.description && (
                    <div className="text-gray-700 mt-2">{edu.description}</div>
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