'use client'

import { useState, useEffect } from 'react'
import { Briefcase, BookmarkIcon, TrendingUp, Clock } from 'lucide-react'
import JobRecommendations from './JobRecommendations'
import { Card, CardContent, CardHeader, CardTitle, Tabs, TabsContent, TabsList, TabsTrigger, Button } from '@agentic-applications/ui'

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

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
      </div>
    )
  }

  return (
    <div className="container mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="space-y-2">
        <h1 className="text-3xl font-bold">Job Dashboard</h1>
        <p className="text-muted-foreground">Your personalized job search hub</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <Card className="bg-gradient-to-br from-blue-50 to-blue-100 dark:from-blue-950 dark:to-blue-900 border-blue-200 dark:border-blue-800">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-blue-700 dark:text-blue-300">
              Recommendations
            </CardTitle>
            <TrendingUp className="h-4 w-4 text-blue-600 dark:text-blue-400" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-900 dark:text-blue-100">
              {stats.totalRecommendations}
            </div>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-br from-green-50 to-green-100 dark:from-green-950 dark:to-green-900 border-green-200 dark:border-green-800">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-green-700 dark:text-green-300">
              Saved Jobs
            </CardTitle>
            <BookmarkIcon className="h-4 w-4 text-green-600 dark:text-green-400" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-900 dark:text-green-100">
              {stats.savedJobs}
            </div>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-br from-purple-50 to-purple-100 dark:from-purple-950 dark:to-purple-900 border-purple-200 dark:border-purple-800">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-purple-700 dark:text-purple-300">
              Applied
            </CardTitle>
            <Briefcase className="h-4 w-4 text-purple-600 dark:text-purple-400" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-purple-900 dark:text-purple-100">
              {stats.appliedJobs}
            </div>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-br from-orange-50 to-orange-100 dark:from-orange-950 dark:to-orange-900 border-orange-200 dark:border-orange-800">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-orange-700 dark:text-orange-300">
              New Today
            </CardTitle>
            <Clock className="h-4 w-4 text-orange-600 dark:text-orange-400" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-orange-900 dark:text-orange-100">
              {stats.newJobsToday}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Jobs Section */}
        <div className="lg:col-span-3">
          <Tabs value={activeTab} onValueChange={(value: string) => setActiveTab(value as typeof activeTab)}>
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="recommendations" className="flex items-center gap-2">
                <TrendingUp className="h-4 w-4" />
                For You
              </TabsTrigger>
              <TabsTrigger value="saved" className="flex items-center gap-2">
                <BookmarkIcon className="h-4 w-4" />
                Saved
              </TabsTrigger>
              <TabsTrigger value="applied" className="flex items-center gap-2">
                <Briefcase className="h-4 w-4" />
                Applied
              </TabsTrigger>
            </TabsList>

            <TabsContent value="recommendations" className="mt-6">
              <JobRecommendations />
            </TabsContent>

            <TabsContent value="saved" className="mt-6">
              <SavedJobsView />
            </TabsContent>

            <TabsContent value="applied" className="mt-6">
              <AppliedJobsView />
            </TabsContent>
          </Tabs>
        </div>

        {/* Recent Activity Sidebar */}
        {recentActivity.length > 0 && (
          <div className="lg:col-span-1">
            <Card className="sticky top-6">
              <CardHeader>
                <CardTitle className="text-lg">Recent Activity</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                {recentActivity.map((activity) => (
                  <div key={activity.id} className="flex items-start gap-3 p-2 hover:bg-muted/50 rounded-lg transition-colors">
                    <div className={`p-1.5 rounded-full ${
                      activity.type === 'job_saved' ? 'bg-blue-100 dark:bg-blue-900' :
                      activity.type === 'job_applied' ? 'bg-green-100 dark:bg-green-900' :
                      'bg-orange-100 dark:bg-orange-900'
                    }`}>
                      {activity.type === 'job_saved' && <BookmarkIcon className="h-3 w-3 text-blue-600 dark:text-blue-400" />}
                      {activity.type === 'job_applied' && <Briefcase className="h-3 w-3 text-green-600 dark:text-green-400" />}
                      {activity.type === 'recommendation_generated' && <TrendingUp className="h-3 w-3 text-orange-600 dark:text-orange-400" />}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium truncate">
                        {activity.title}
                      </p>
                      <p className="text-xs text-muted-foreground">
                        {activity.company} • {activity.timestamp}
                      </p>
                    </div>
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>
        )}
      </div>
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
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
      </div>
    )
  }

  return (
    <Card>
      <CardContent className="flex flex-col items-center justify-center py-12 text-center">
        <BookmarkIcon className="h-12 w-12 text-muted-foreground mb-4" />
        <h3 className="text-lg font-medium mb-2">No saved jobs yet</h3>
        <p className="text-muted-foreground mb-4 max-w-sm">
          Start saving interesting job opportunities by clicking the bookmark icon on job listings.
        </p>
        <Button onClick={() => window.location.href = '#recommendations'}>
          Browse Recommendations
        </Button>
      </CardContent>
    </Card>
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
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
      </div>
    )
  }

  return (
    <Card>
      <CardContent className="flex flex-col items-center justify-center py-12 text-center">
        <Briefcase className="h-12 w-12 text-muted-foreground mb-4" />
        <h3 className="text-lg font-medium mb-2">No applications yet</h3>
        <p className="text-muted-foreground mb-4 max-w-sm">
          When you apply to jobs through our platform, they'll appear here for easy tracking.
        </p>
        <Button onClick={() => window.location.href = '#recommendations'}>
          Find Jobs to Apply
        </Button>
      </CardContent>
    </Card>
  )
}

export default JobsDashboard