import type { Metadata } from 'next'
import JobsDashboard from './_components/JobsDashboard'

export const metadata: Metadata = {
  title: 'Job Search Dashboard - Agent CV | AI-Powered Job Discovery & Tracking',
  description: 'Discover personalized job recommendations with AI matching, track applications, analyze job market trends, and accelerate your career with intelligent job search tools.',
  openGraph: {
    title: 'Job Search Dashboard - Agent CV | AI-Powered Job Discovery & Tracking',
    description: 'Discover personalized job recommendations with AI matching, track applications, analyze job market trends, and accelerate your career with intelligent job search tools.',
    url: 'https://agentcv.com/jobs',
  },
  twitter: {
    title: 'Job Search Dashboard - Agent CV | AI-Powered Job Discovery & Tracking',
    description: 'Discover personalized job recommendations with AI matching, track applications, and accelerate your career with intelligent job search tools.',
  },
  robots: {
    index: false,
    follow: false,
  },
}

export default function JobsPage() {
  return <JobsDashboard />
}