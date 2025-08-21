// Shared types for the AI Resume Generator application

export interface User {
  id: string
  email: string
  name: string
  createdAt: Date
  updatedAt: Date
}

export interface Resume {
  id: string
  userId: string
  title: string
  content: string
  templateId?: string
  createdAt: Date
  updatedAt: Date
}

export interface JobApplication {
  id: string
  userId: string
  resumeId: string
  jobTitle: string
  company: string
  description: string
  status: 'draft' | 'applied' | 'interview' | 'rejected' | 'accepted'
  createdAt: Date
  updatedAt: Date
}