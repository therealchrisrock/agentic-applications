import { useState, useEffect } from 'react'
import { Briefcase, BookmarkIcon, Search, TrendingUp, MapPin, Clock } from 'lucide-react'
import JobRecommendations from './JobRecommendations'

interface DashboardStats {
  totalRecommendations: number
  savedJobs: number
  appliedJobs: number
  newJobsToday: number
}

interface RecentActivity {
  id: string
  type: 'job_saved' | 'job_applied' | 'recommendation_generated'
  title: string
  company: string
  timestamp: string
}

const JobsDashboard = () => {
  const [activeTab, setActiveTab] = useState<'recommendations' | 'saved' | 'applied'>('recommendations')
  const [stats, setStats] = useState<DashboardStats>({
    totalRecommendations: 0,
    savedJobs: 0,
    appliedJobs: 0,
    newJobsToday: 0
  })
  const [recentActivity, setRecentActivity] = useState<RecentActivity[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    try {
      setLoading(true)
      
      // Simulate API calls for dashboard data
      // TODO: Replace with actual API calls
      await new Promise(resolve => setTimeout(resolve, 1000))
      
      setStats({
        totalRecommendations: 47,
        savedJobs: 12,
        appliedJobs: 8,
        newJobsToday: 15
      })
      
      setRecentActivity([
        {
          id: '1',
          type: 'job_saved',
          title: 'Senior React Developer',
          company: 'Spotify',
          timestamp: '2 hours ago'
        },
        {
          id: '2',
          type: 'job_applied',
          title: 'Full Stack Engineer',
          company: 'Stripe',
          timestamp: '1 day ago'
        },
        {
          id: '3',
          type: 'recommendation_generated',
          title: 'Machine Learning Engineer',
          company: 'OpenAI',
          timestamp: '1 day ago'
        }
      ])
      
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error)
    } finally {
      setLoading(false)
    }
  }

  const tabs = [
    { id: 'recommendations' as const, label: 'For You', icon: TrendingUp },
    { id: 'saved' as const, label: 'Saved', icon: BookmarkIcon },
    { id: 'applied' as const, label: 'Applied', icon: Briefcase }
  ]

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="flex flex-col h-full bg-gray-50">
      {/* Header with Stats */}
      <div className="bg-white border-b border-gray-200 p-4">
        <div className="mb-4">
          <h1 className="text-lg font-semibold text-gray-900">Job Dashboard</h1>
          <p className="text-sm text-gray-500">Your personalized job search hub</p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-2 gap-3 mb-4">
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-blue-600 uppercase tracking-wide">
                  Recommendations
                </p>
                <p className="text-lg font-semibold text-blue-900">
                  {stats.totalRecommendations}
                </p>
              </div>
              <TrendingUp className="h-6 w-6 text-blue-500" />
            </div>
          </div>

          <div className="bg-green-50 border border-green-200 rounded-lg p-3">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-green-600 uppercase tracking-wide">
                  Saved Jobs
                </p>
                <p className="text-lg font-semibold text-green-900">
                  {stats.savedJobs}
                </p>
              </div>
              <BookmarkIcon className="h-6 w-6 text-green-500" />
            </div>
          </div>

          <div className="bg-purple-50 border border-purple-200 rounded-lg p-3">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-purple-600 uppercase tracking-wide">
                  Applied
                </p>
                <p className="text-lg font-semibold text-purple-900">
                  {stats.appliedJobs}
                </p>
              </div>
              <Briefcase className="h-6 w-6 text-purple-500" />
            </div>
          </div>

          <div className="bg-orange-50 border border-orange-200 rounded-lg p-3">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs font-medium text-orange-600 uppercase tracking-wide">
                  New Today
                </p>
                <p className="text-lg font-semibold text-orange-900">
                  {stats.newJobsToday}
                </p>
              </div>
              <Clock className="h-6 w-6 text-orange-500" />
            </div>
          </div>
        </div>

        {/* Navigation Tabs */}
        <div className="flex border-b border-gray-200">
          {tabs.map((tab) => {
            const Icon = tab.icon
            const isActive = activeTab === tab.id
            
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 px-3 py-2 text-sm font-medium border-b-2 transition-colors ${
                  isActive
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <Icon className="h-4 w-4" />
                {tab.label}
              </button>
            )
          })}
        </div>
      </div>

      {/* Content Area */}
      <div className="flex-1 overflow-hidden">
        {activeTab === 'recommendations' && <JobRecommendations />}
        {activeTab === 'saved' && <SavedJobsView />}
        {activeTab === 'applied' && <AppliedJobsView />}
      </div>

      {/* Recent Activity Sidebar (when space allows) */}
      {recentActivity.length > 0 && (
        <div className="hidden lg:block fixed right-4 top-4 w-72 bg-white rounded-lg shadow-lg border border-gray-200 max-h-96 overflow-y-auto">
          <div className="p-4 border-b border-gray-200">
            <h3 className="font-medium text-gray-900">Recent Activity</h3>
          </div>
          <div className="p-2">
            {recentActivity.map((activity) => (
              <div key={activity.id} className="flex items-start gap-3 p-2 hover:bg-gray-50 rounded">
                <div className={`p-1 rounded-full ${
                  activity.type === 'job_saved' ? 'bg-blue-100' :
                  activity.type === 'job_applied' ? 'bg-green-100' :
                  'bg-orange-100'
                }`}>
                  {activity.type === 'job_saved' && <BookmarkIcon className="h-3 w-3 text-blue-600" />}
                  {activity.type === 'job_applied' && <Briefcase className="h-3 w-3 text-green-600" />}
                  {activity.type === 'recommendation_generated' && <TrendingUp className="h-3 w-3 text-orange-600" />}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900 truncate">
                    {activity.title}
                  </p>
                  <p className="text-xs text-gray-500">
                    {activity.company} • {activity.timestamp}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

// Saved Jobs View Component
const SavedJobsView = () => {
  const [savedJobs, setSavedJobs] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchSavedJobs()
  }, [])

  const fetchSavedJobs = async () => {
    try {
      setLoading(true)
      // TODO: Implement API call to fetch saved jobs
      await new Promise(resolve => setTimeout(resolve, 1000))
      setSavedJobs([])
    } catch (error) {
      console.error('Failed to fetch saved jobs:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="flex flex-col items-center justify-center h-64 text-center p-8">
      <BookmarkIcon className="h-12 w-12 text-gray-400 mb-4" />
      <h3 className="text-lg font-medium text-gray-900 mb-2">No saved jobs yet</h3>
      <p className="text-gray-500 max-w-sm">
        Start saving interesting job opportunities by clicking the bookmark icon on job listings.
      </p>
      <button
        onClick={() => window.location.href = '#recommendations'}
        className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-md text-sm font-medium hover:bg-blue-700"
      >
        Browse Recommendations
      </button>
    </div>
  )
}

// Applied Jobs View Component
const AppliedJobsView = () => {
  const [appliedJobs, setAppliedJobs] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchAppliedJobs()
  }, [])

  const fetchAppliedJobs = async () => {
    try {
      setLoading(true)
      // TODO: Implement API call to fetch applied jobs
      await new Promise(resolve => setTimeout(resolve, 1000))
      setAppliedJobs([])
    } catch (error) {
      console.error('Failed to fetch applied jobs:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="flex flex-col items-center justify-center h-64 text-center p-8">
      <Briefcase className="h-12 w-12 text-gray-400 mb-4" />
      <h3 className="text-lg font-medium text-gray-900 mb-2">No applications yet</h3>
      <p className="text-gray-500 max-w-sm">
        When you apply to jobs through our platform, they'll appear here for easy tracking.
      </p>
      <button
        onClick={() => window.location.href = '#recommendations'}
        className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-md text-sm font-medium hover:bg-blue-700"
      >
        Find Jobs to Apply
      </button>
    </div>
  )
}

export default JobsDashboard