"use client";

import { useState } from "react";
import { Button } from "@agentic-applications/ui";
import { PlusIcon, TrashIcon, CheckIcon } from "@heroicons/react/24/outline";
import { api } from "~/trpc/react";
import { type CertificationData } from "../types";

interface EditableCertificationsStepProps {
  certifications: CertificationData[];
  onUpdate: () => void;
}

export function EditableCertificationsStep({ certifications, onUpdate }: EditableCertificationsStepProps) {
  const [localCertifications, setLocalCertifications] = useState<CertificationData[]>(certifications);
  const [isEditing, setIsEditing] = useState<Record<string, boolean>>({});

  const addCertification = api.profile.addCertification.useMutation({
    onSuccess: () => {
      onUpdate();
      setIsEditing({});
    },
  });

  const updateCertification = api.profile.updateCertification.useMutation({
    onSuccess: () => {
      onUpdate();
      setIsEditing({});
    },
  });

  const deleteCertification = api.profile.deleteCertification.useMutation({
    onSuccess: () => {
      onUpdate();
      setIsEditing({});
    },
  });

  const handleAdd = () => {
    const newCertification: CertificationData = {
      id: `new-${Date.now()}`,
      name: "",
      issuer: "",
      issueDate: "",
      expirationDate: "",
      credentialId: "",
      credentialUrl: "",
    };
    setLocalCertifications([...localCertifications, newCertification]);
    setIsEditing({ ...isEditing, [newCertification.id]: true });
  };

  const handleUpdate = (id: string, field: keyof CertificationData, value: string) => {
    setLocalCertifications(localCertifications.map(cert => 
      cert.id === id ? { ...cert, [field]: value } : cert
    ));
  };

  const handleSave = async (certData: CertificationData) => {
    try {
      const dataToSave = {
        name: certData.name,
        issuer: certData.issuer,
        issueDate: certData.issueDate ? new Date(certData.issueDate) : undefined,
        expirationDate: certData.expirationDate ? new Date(certData.expirationDate) : undefined,
        credentialId: certData.credentialId || undefined,
        credentialUrl: certData.credentialUrl || undefined,
      };

      if (certData.id.startsWith('new-')) {
        await addCertification.mutateAsync(dataToSave);
      } else {
        await updateCertification.mutateAsync({
          id: certData.id,
          ...dataToSave,
        });
      }
    } catch (error) {
      console.error('Failed to save certification:', error);
    }
  };

  const handleDelete = async (id: string) => {
    if (id.startsWith('new-')) {
      setLocalCertifications(localCertifications.filter(cert => cert.id !== id));
      const newIsEditing = { ...isEditing };
      delete newIsEditing[id];
      setIsEditing(newIsEditing);
    } else {
      await deleteCertification.mutateAsync({ id });
    }
  };

  const handleEdit = (id: string) => {
    setIsEditing({ ...isEditing, [id]: true });
  };

  const handleCancel = (id: string) => {
    if (id.startsWith('new-')) {
      setLocalCertifications(localCertifications.filter(cert => cert.id !== id));
    } else {
      // Reset to original data
      const originalCert = certifications.find(cert => cert.id === id);
      if (originalCert) {
        setLocalCertifications(localCertifications.map(cert => 
          cert.id === id ? originalCert : cert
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
          Manage your certifications and professional credentials. Click "Edit" to modify existing entries or add new ones.
        </p>
        <Button
          type="button"
          variant="outline"
          onClick={handleAdd}
          className="flex items-center"
        >
          <PlusIcon className="w-4 h-4 mr-2" />
          Add Certification
        </Button>
      </div>

      {localCertifications.length === 0 ? (
        <div className="text-center py-12 bg-gray-50 rounded-lg">
          <p className="text-gray-500 mb-4">No certifications added yet</p>
          <Button type="button" onClick={handleAdd}>
            Add Your First Certification
          </Button>
        </div>
      ) : (
        <div className="space-y-6">
          {localCertifications.map((cert, index) => (
            <div key={cert.id} className="border rounded-lg p-6 bg-gray-50">
              <div className="flex justify-between items-center mb-4">
                <h3 className="text-lg font-medium text-gray-900">
                  Certification {index + 1}
                </h3>
                <div className="flex items-center space-x-2">
                  {!isEditing[cert.id] ? (
                    <>
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        onClick={() => handleEdit(cert.id)}
                      >
                        Edit
                      </Button>
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        onClick={() => handleDelete(cert.id)}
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
                        onClick={() => handleSave(cert)}
                        disabled={!cert.name || !cert.issuer || addCertification.isPending || updateCertification.isPending}
                      >
                        <CheckIcon className="w-4 h-4 mr-2" />
                        Save
                      </Button>
                      <Button
                        type="button"
                        variant="outline"
                        size="sm"
                        onClick={() => handleCancel(cert.id)}
                      >
                        Cancel
                      </Button>
                    </>
                  )}
                </div>
              </div>

              {isEditing[cert.id] ? (
                <div className="space-y-4">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Certification Name *
                      </label>
                      <input
                        type="text"
                        value={cert.name}
                        onChange={(e) => handleUpdate(cert.id, 'name', e.target.value)}
                        placeholder="e.g., AWS Certified Solutions Architect"
                        className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        required
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Issuer *
                      </label>
                      <input
                        type="text"
                        value={cert.issuer}
                        onChange={(e) => handleUpdate(cert.id, 'issuer', e.target.value)}
                        placeholder="e.g., Amazon Web Services"
                        className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        required
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Issue Date
                      </label>
                      <input
                        type="month"
                        value={cert.issueDate}
                        onChange={(e) => handleUpdate(cert.id, 'issueDate', e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Expiration Date (optional)
                      </label>
                      <input
                        type="month"
                        value={cert.expirationDate}
                        onChange={(e) => handleUpdate(cert.id, 'expirationDate', e.target.value)}
                        className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Credential ID (optional)
                      </label>
                      <input
                        type="text"
                        value={cert.credentialId}
                        onChange={(e) => handleUpdate(cert.id, 'credentialId', e.target.value)}
                        placeholder="e.g., ABC123456789"
                        className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Credential URL (optional)
                      </label>
                      <input
                        type="url"
                        value={cert.credentialUrl}
                        onChange={(e) => handleUpdate(cert.id, 'credentialUrl', e.target.value)}
                        placeholder="https://verify.example.com/cert/123"
                        className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                      />
                    </div>
                  </div>
                </div>
              ) : (
                <div className="space-y-2">
                  <div className="text-lg font-semibold">{cert.name}</div>
                  <div className="text-gray-700 font-medium">{cert.issuer}</div>
                  {(cert.issueDate || cert.expirationDate) && (
                    <div className="text-gray-600">
                      {cert.issueDate && `Issued: ${cert.issueDate}`}
                      {cert.issueDate && cert.expirationDate && ' • '}
                      {cert.expirationDate && `Expires: ${cert.expirationDate}`}
                    </div>
                  )}
                  {cert.credentialId && (
                    <div className="text-gray-600">
                      <strong>Credential ID:</strong> {cert.credentialId}
                    </div>
                  )}
                  {cert.credentialUrl && (
                    <div className="text-gray-600">
                      <a 
                        href={cert.credentialUrl} 
                        target="_blank" 
                        rel="noopener noreferrer"
                        className="text-blue-600 hover:text-blue-800 underline"
                      >
                        View Credential
                      </a>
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