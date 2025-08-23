"use client";

import { useState } from "react";
import { Button } from "@agentic-applications/ui";
import { PlusIcon, TrashIcon, CheckIcon } from "@heroicons/react/24/outline";
import { api } from "~/trpc/react";
import { type SkillData } from "../types";

interface EditableSkillsStepProps {
  skills: SkillData[];
  onUpdate: () => void;
}

export function EditableSkillsStep({ skills, onUpdate }: EditableSkillsStepProps) {
  const [localSkills, setLocalSkills] = useState<SkillData[]>(skills);
  const [isEditing, setIsEditing] = useState<Record<string, boolean>>({});

  const addSkill = api.profile.addSkill.useMutation({
    onSuccess: () => {
      onUpdate();
      setIsEditing({});
    },
  });

  const updateSkill = api.profile.updateSkill.useMutation({
    onSuccess: () => {
      onUpdate();
      setIsEditing({});
    },
  });

  const deleteSkill = api.profile.deleteSkill.useMutation({
    onSuccess: () => {
      onUpdate();
      setIsEditing({});
    },
  });

  const handleAdd = () => {
    const newSkill: SkillData = {
      id: `new-${Date.now()}`,
      name: "",
      category: "technical",
      level: "intermediate",
    };
    setLocalSkills([...localSkills, newSkill]);
    setIsEditing({ ...isEditing, [newSkill.id]: true });
  };

  const handleUpdate = (id: string, field: keyof SkillData, value: string) => {
    setLocalSkills(localSkills.map(skill => 
      skill.id === id ? { ...skill, [field]: value } : skill
    ));
  };

  const handleSave = async (skillData: SkillData) => {
    try {
      const dataToSave = {
        name: skillData.name,
        category: skillData.category as "technical" | "soft" | "language",
        level: skillData.level as "beginner" | "intermediate" | "advanced" | "expert" | undefined,
      };

      if (skillData.id.startsWith('new-')) {
        await addSkill.mutateAsync(dataToSave);
      } else {
        await updateSkill.mutateAsync({
          id: skillData.id,
          ...dataToSave,
        });
      }
    } catch (error) {
      console.error('Failed to save skill:', error);
    }
  };

  const handleDelete = async (id: string) => {
    if (id.startsWith('new-')) {
      setLocalSkills(localSkills.filter(skill => skill.id !== id));
      const newIsEditing = { ...isEditing };
      delete newIsEditing[id];
      setIsEditing(newIsEditing);
    } else {
      await deleteSkill.mutateAsync({ id });
    }
  };

  const handleEdit = (id: string) => {
    setIsEditing({ ...isEditing, [id]: true });
  };

  const handleCancel = (id: string) => {
    if (id.startsWith('new-')) {
      setLocalSkills(localSkills.filter(skill => skill.id !== id));
    } else {
      // Reset to original data
      const originalSkill = skills.find(skill => skill.id === id);
      if (originalSkill) {
        setLocalSkills(localSkills.map(skill => 
          skill.id === id ? originalSkill : skill
        ));
      }
    }
    const newIsEditing = { ...isEditing };
    delete newIsEditing[id];
    setIsEditing(newIsEditing);
  };

  const getSkillsByCategory = (category: "technical" | "soft" | "language") => {
    return localSkills.filter(skill => skill.category === category);
  };

  const renderSkillsCategory = (category: "technical" | "soft" | "language", title: string) => {
    const categorySkills = getSkillsByCategory(category);
    
    return (
      <div key={category} className="space-y-4">
        <h4 className="text-md font-semibold text-gray-800">{title}</h4>
        {categorySkills.length === 0 ? (
          <div className="text-gray-500 text-sm">No {title.toLowerCase()} skills added yet</div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {categorySkills.map((skill) => (
              <div key={skill.id} className="border rounded-lg p-4 bg-white">
                <div className="flex justify-between items-start mb-2">
                  <div className="flex-1">
                    {!isEditing[skill.id] ? (
                      <div>
                        <div className="font-medium text-gray-900">{skill.name}</div>
                        {skill.level && (
                          <div className="text-sm text-gray-600 capitalize">{skill.level}</div>
                        )}
                      </div>
                    ) : (
                      <div className="space-y-3">
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-1">
                            Skill Name *
                          </label>
                          <input
                            type="text"
                            value={skill.name}
                            onChange={(e) => handleUpdate(skill.id, 'name', e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                            required
                          />
                        </div>
                        <div>
                          <label className="block text-sm font-medium text-gray-700 mb-1">
                            Level
                          </label>
                          <select
                            value={skill.level || ""}
                            onChange={(e) => handleUpdate(skill.id, 'level', e.target.value)}
                            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                          >
                            <option value="">Select level</option>
                            <option value="beginner">Beginner</option>
                            <option value="intermediate">Intermediate</option>
                            <option value="advanced">Advanced</option>
                            <option value="expert">Expert</option>
                          </select>
                        </div>
                      </div>
                    )}
                  </div>
                  
                  <div className="flex items-center space-x-1 ml-2">
                    {!isEditing[skill.id] ? (
                      <>
                        <Button
                          type="button"
                          variant="outline"
                          size="sm"
                          onClick={() => handleEdit(skill.id)}
                        >
                          Edit
                        </Button>
                        <Button
                          type="button"
                          variant="outline"
                          size="sm"
                          onClick={() => handleDelete(skill.id)}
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
                          onClick={() => handleSave(skill)}
                          disabled={!skill.name || addSkill.isPending || updateSkill.isPending}
                        >
                          <CheckIcon className="w-4 h-4 mr-1" />
                          Save
                        </Button>
                        <Button
                          type="button"
                          variant="outline"
                          size="sm"
                          onClick={() => handleCancel(skill.id)}
                        >
                          Cancel
                        </Button>
                      </>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <p className="text-gray-600">
          Manage your skills across different categories. Click "Edit" to modify existing skills or add new ones.
        </p>
        <div className="flex space-x-2">
          <select
            onChange={(e) => {
              const category = e.target.value as "technical" | "soft" | "language";
              if (category) {
                const newSkill: SkillData = {
                  id: `new-${Date.now()}`,
                  name: "",
                  category,
                  level: "intermediate",
                };
                setLocalSkills([...localSkills, newSkill]);
                setIsEditing({ ...isEditing, [newSkill.id]: true });
                e.target.value = ""; // Reset select
              }
            }}
            className="px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          >
            <option value="">Add Skill...</option>
            <option value="technical">Technical Skill</option>
            <option value="soft">Soft Skill</option>
            <option value="language">Language</option>
          </select>
        </div>
      </div>

      {localSkills.length === 0 ? (
        <div className="text-center py-12 bg-gray-50 rounded-lg">
          <p className="text-gray-500 mb-4">No skills added yet</p>
          <p className="text-gray-400 text-sm">Use the "Add Skill..." dropdown above to get started</p>
        </div>
      ) : (
        <div className="space-y-8">
          {renderSkillsCategory("technical", "Technical Skills")}
          {renderSkillsCategory("soft", "Soft Skills")}
          {renderSkillsCategory("language", "Languages")}
        </div>
      )}
    </div>
  );
}