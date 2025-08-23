import { useState, useEffect } from 'react'
import JobsDashboard from './JobsDashboard'
import JobRecommendations from './JobRecommendations'
import JobCard from './JobCard'
import './styles/jobs.css'

/**
 * Integration example showing how to use the job components
 * in different contexts within the browser extension
 */

// Example 1: Main dashboard integration
export const MainSidePanelView = () => {
  return (
    <div className="h-full bg-gray-50">
      <JobsDashboard />
    </div>
  )
}

// Example 2: Standalone job recommendations
export const JobRecommendationsView = () => {
  return (
    <div className="h-full">
      <JobRecommendations />
    </div>
  )
}

// Example 3: Compact job cards for quick view
export const CompactJobsView = () => {
  const [jobs, setJobs] = useState([])
  const [loading, setLoading] = useState(true)
  const [savedJobs, setSavedJobs] = useState(new Set())

  useEffect(() => {
    fetchTopRecommendations()
  }, [])

  const fetchTopRecommendations = async () => {
    try {
      setLoading(true)
      const response = await fetch('/api/v1/jobs/recommendations?results_wanted=5', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('auth_token')}`,
          'Content-Type': 'application/json'
        }
      })
      
      if (!response.ok) throw new Error('Failed to fetch jobs')
      
      const data = await response.json()
      setJobs(data.jobs)
    } catch (error) {
      console.error('Error fetching jobs:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSaveJob = (jobId: string) => {
    setSavedJobs(prev => {
      const newSet = new Set(prev)
      if (newSet.has(jobId)) {
        newSet.delete(jobId)
        // API call to unsave
        fetch(`/api/v1/jobs/save/${jobId}`, {
          method: 'DELETE',
          headers: { 'Authorization': `Bearer ${localStorage.getItem('auth_token')}` }
        })
      } else {
        newSet.add(jobId)
        // API call to save
        fetch(`/api/v1/jobs/save/${jobId}`, {
          method: 'POST',
          headers: { 'Authorization': `Bearer ${localStorage.getItem('auth_token')}` }
        })
      }
      return newSet
    })
  }

  if (loading) {
    return (
      <div className="p-4 space-y-3">
        {[...Array(3)].map((_, i) => (
          <div key={i} className="job-skeleton h-24 rounded-lg"></div>
        ))}
      </div>
    )
  }

  return (
    <div className="p-4 space-y-3">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-gray-900">Top Matches</h2>
        <button 
          onClick={() => window.location.href = '#recommendations'}
          className="text-sm text-blue-600 hover:text-blue-800"
        >
          View All
        </button>
      </div>
      
      {jobs.map((job) => (
        <JobCard
          key={job.id}
          job={job}
          isCompact={true}
          isSaved={savedJobs.has(job.id)}
          onSave={() => handleSaveJob(job.id)}
          showMatchScore={true}
        />
      ))}
    </div>
  )
}

// Example 4: Job notification component
export const JobNotification = ({ job, onDismiss, onView }) => {
  return (
    <div className="bg-white border border-blue-200 rounded-lg shadow-lg p-4 m-4 max-w-sm">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-2">
            <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
              New Match
            </span>
            {job.relevance_score > 0.8 && (
              <span className="text-xs">🔥</span>
            )}
          </div>
          
          <h3 className="text-sm font-semibold text-gray-900 mb-1">
            {job.title}
          </h3>
          
          <p className="text-xs text-gray-600 mb-2">
            {job.company} • {job.location.city}
          </p>
          
          {job.salary && (
            <p className="text-xs text-green-600 font-medium">
              {job.salary.min_salary && `$${job.salary.min_salary.toLocaleString()}+`}
            </p>
          )}
        </div>
        
        <button
          onClick={onDismiss}
          className="text-gray-400 hover:text-gray-600 ml-2"
        >
          ×
        </button>
      </div>
      
      <div className="flex gap-2 mt-3">
        <button
          onClick={onView}
          className="flex-1 bg-blue-600 text-white px-3 py-2 rounded text-xs font-medium hover:bg-blue-700"
        >
          View Details
        </button>
        <button
          onClick={() => handleSaveJob(job.id)}
          className="px-3 py-2 border border-gray-300 text-gray-700 rounded text-xs hover:bg-gray-50"
        >
          Save
        </button>
      </div>
    </div>
  )
}

// Example 5: Job search widget for any page
export const QuickJobSearchWidget = () => {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(false)

  const handleSearch = async (searchTerm: string) => {
    if (!searchTerm.trim()) {
      setResults([])
      return
    }

    try {
      setLoading(true)
      const response = await fetch(`/api/v1/jobs/search?q=${encodeURIComponent(searchTerm)}&results_wanted=3`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('auth_token')}`,
          'Content-Type': 'application/json'
        }
      })
      
      if (!response.ok) throw new Error('Search failed')
      
      const data = await response.json()
      setResults(data.jobs)
    } catch (error) {
      console.error('Search error:', error)
      setResults([])
    } finally {
      setLoading(false)
    }
  }

  // Debounce search
  useEffect(() => {
    const timer = setTimeout(() => {
      handleSearch(query)
    }, 300)

    return () => clearTimeout(timer)
  }, [query])

  return (
    <div className="relative">
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="Search jobs..."
        className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500 search-input"
      />
      
      {(results.length > 0 || loading) && (
        <div className="absolute top-full left-0 right-0 bg-white border border-gray-200 rounded-md shadow-lg mt-1 z-50 max-h-64 overflow-y-auto">
          {loading ? (
            <div className="p-3 text-center text-gray-500 text-sm">
              Searching...
            </div>
          ) : (
            results.map((job) => (
              <div
                key={job.id}
                className="p-3 hover:bg-gray-50 border-b border-gray-100 last:border-b-0 cursor-pointer"
                onClick={() => window.open(job.external_url, '_blank')}
              >
                <div className="text-sm font-medium text-gray-900 truncate">
                  {job.title}
                </div>
                <div className="text-xs text-gray-500">
                  {job.company} • {job.location.city}
                </div>
                {job.salary && (
                  <div className="text-xs text-green-600 mt-1">
                    {job.salary.min_salary && `$${job.salary.min_salary.toLocaleString()}+`}
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      )}
    </div>
  )
}

// Example 6: Usage in main App component
export const JobIntegratedApp = () => {
  const [currentView, setCurrentView] = useState('dashboard')
  const [notifications, setNotifications] = useState([])

  useEffect(() => {
    // Listen for new job matches
    const checkForNewJobs = async () => {
      try {
        const response = await fetch('/api/v1/jobs/recommendations?results_wanted=1', {
          headers: {
            'Authorization': `Bearer ${localStorage.getItem('auth_token')}`,
            'Content-Type': 'application/json'
          }
        })
        
        if (response.ok) {
          const data = await response.json()
          if (data.jobs.length > 0 && data.jobs[0].relevance_score > 0.8) {
            setNotifications(prev => [...prev, data.jobs[0]])
          }
        }
      } catch (error) {
        console.error('Error checking for new jobs:', error)
      }
    }

    // Check every 30 minutes
    const interval = setInterval(checkForNewJobs, 30 * 60 * 1000)
    return () => clearInterval(interval)
  }, [])

  const renderCurrentView = () => {
    switch (currentView) {
      case 'dashboard':
        return <JobsDashboard />
      case 'recommendations':
        return <JobRecommendations />
      case 'compact':
        return <CompactJobsView />
      default:
        return <JobsDashboard />
    }
  }

  return (
    <div className="h-full relative">
      {/* Main content */}
      {renderCurrentView()}
      
      {/* Job notifications */}
      <div className="fixed top-4 right-4 space-y-2 z-50">
        {notifications.map((job, index) => (
          <JobNotification
            key={job.id}
            job={job}
            onDismiss={() => {
              setNotifications(prev => prev.filter((_, i) => i !== index))
            }}
            onView={() => {
              setCurrentView('recommendations')
              setNotifications(prev => prev.filter((_, i) => i !== index))
            }}
          />
        ))}
      </div>
    </div>
  )
}

// Export all components for easy integration
export {
  JobsDashboard,
  JobRecommendations,
  JobCard,
  QuickJobSearchWidget
}