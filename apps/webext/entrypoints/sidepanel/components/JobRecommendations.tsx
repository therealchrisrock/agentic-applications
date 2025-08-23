import { useState, useEffect, useCallback } from 'react'
import { Search, Filter, BookmarkPlus, ExternalLink, MapPin, DollarSign, Clock, Building2, Zap } from 'lucide-react'

interface JobLocation {
  city: string
  state?: string | null
  country: string
}

interface JobSalary {
  min_salary?: number | null
  max_salary?: number | null
  currency: string
  interval: string
}

interface Job {
  id: string
  title: string
  company: string
  location: JobLocation
  description: string
  source: string
  external_url: string
  date_posted: string
  job_type?: string | null
  salary?: JobSalary | null
  benefits: string[]
  requirements: string[]
  is_remote: boolean
  relevance_score?: number | null
  created_at: string
}

interface JobSearchResponse {
  jobs: Job[]
  total_found: number
  search_metadata: {
    search_term: string
    location?: string
    raw_results: number
    filtered_results: number
  }
}

interface JobFilters {
  location: string
  jobType: string
  isRemote: boolean | null
  salaryMin: string
  datePosted: string
}

const JobRecommendations = () => {
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [searchQuery, setSearchQuery] = useState('software engineer')
  const [filters, setFilters] = useState<JobFilters>({
    location: '',
    jobType: '',
    isRemote: null,
    salaryMin: '',
    datePosted: ''
  })
  const [showFilters, setShowFilters] = useState(false)
  const [selectedJob, setSelectedJob] = useState<Job | null>(null)
  const [savedJobs, setSavedJobs] = useState<Set<string>>(new Set())

  const fetchJobs = useCallback(async () => {
    try {
      setLoading(true)
      setError(null)

      // Build query parameters
      const params = new URLSearchParams({
        q: searchQuery,
        results_wanted: '50'
      })

      if (filters.location) params.append('location', filters.location)
      if (filters.jobType) params.append('job_type', filters.jobType)
      if (filters.isRemote !== null) params.append('is_remote', filters.isRemote.toString())
      if (filters.salaryMin) params.append('salary_min', filters.salaryMin)
      if (filters.datePosted) params.append('date_posted', filters.datePosted)

      const response = await fetch(`/api/v1/jobs/search?${params}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('auth_token')}`,
          'Content-Type': 'application/json'
        }
      })

      if (!response.ok) {
        throw new Error(`Failed to fetch jobs: ${response.statusText}`)
      }

      const data: JobSearchResponse = await response.json()
      
      // Sort by relevance score (descending) and date posted (newest first)
      const sortedJobs = data.jobs.sort((a, b) => {
        const scoreA = a.relevance_score || 0
        const scoreB = b.relevance_score || 0
        if (scoreA !== scoreB) return scoreB - scoreA
        return new Date(b.date_posted).getTime() - new Date(a.date_posted).getTime()
      })

      setJobs(sortedJobs)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch jobs')
      console.error('Job fetch error:', err)
    } finally {
      setLoading(false)
    }
  }, [searchQuery, filters])

  useEffect(() => {
    fetchJobs()
  }, [fetchJobs])

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault()
    fetchJobs()
  }

  const handleFilterChange = (key: keyof JobFilters, value: any) => {
    setFilters(prev => ({ ...prev, [key]: value }))
  }

  const handleSaveJob = (jobId: string) => {
    setSavedJobs(prev => {
      const newSet = new Set(prev)
      if (newSet.has(jobId)) {
        newSet.delete(jobId)
      } else {
        newSet.add(jobId)
      }
      return newSet
    })
    // TODO: Persist to backend
  }

  const formatSalary = (salary: JobSalary) => {
    const { min_salary, max_salary, currency, interval } = salary
    
    if (min_salary && max_salary) {
      return `${currency} ${min_salary.toLocaleString()} - ${max_salary.toLocaleString()} ${interval}`
    } else if (min_salary) {
      return `${currency} ${min_salary.toLocaleString()}+ ${interval}`
    } else if (max_salary) {
      return `Up to ${currency} ${max_salary.toLocaleString()} ${interval}`
    }
    return 'Salary not specified'
  }

  const formatLocation = (location: JobLocation) => {
    if (location.state) {
      return `${location.city}, ${location.state}`
    }
    return location.city
  }

  const getTimeAgo = (dateString: string) => {
    const date = new Date(dateString)
    const now = new Date()
    const diffTime = Math.abs(now.getTime() - date.getTime())
    const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24))
    
    if (diffDays === 0) return 'Today'
    if (diffDays === 1) return 'Yesterday'
    if (diffDays < 7) return `${diffDays} days ago`
    if (diffDays < 30) return `${Math.floor(diffDays / 7)} weeks ago`
    return `${Math.floor(diffDays / 30)} months ago`
  }

  if (error) {
    return (
      <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
        <div className="flex items-center gap-2 text-red-800">
          <span className="text-sm font-medium">Error loading jobs</span>
        </div>
        <p className="text-sm text-red-600 mt-1">{error}</p>
        <button 
          onClick={fetchJobs}
          className="mt-2 text-sm text-red-700 underline hover:text-red-900"
        >
          Try again
        </button>
      </div>
    )
  }

  return (
    <div className="flex flex-col h-full bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 p-4">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h1 className="text-lg font-semibold text-gray-900">Job Recommendations</h1>
            <p className="text-sm text-gray-500">Personalized opportunities just for you</p>
          </div>
          <button
            onClick={() => setShowFilters(!showFilters)}
            className={`p-2 rounded-md border ${showFilters ? 'bg-blue-50 border-blue-300' : 'border-gray-300'} hover:bg-gray-50`}
          >
            <Filter className="h-4 w-4" />
          </button>
        </div>

        {/* Search Bar */}
        <form onSubmit={handleSearch} className="flex gap-2">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search for jobs..."
              className="w-full pl-9 pr-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="px-4 py-2 bg-blue-600 text-white rounded-md text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Search
          </button>
        </form>

        {/* Filters */}
        {showFilters && (
          <div className="mt-4 p-3 bg-gray-50 rounded-lg border border-gray-200">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium text-gray-700 mb-1">Location</label>
                <input
                  type="text"
                  value={filters.location}
                  onChange={(e) => handleFilterChange('location', e.target.value)}
                  placeholder="e.g., San Francisco, CA"
                  className="w-full px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
                />
              </div>

              <div>
                <label className="block text-xs font-medium text-gray-700 mb-1">Job Type</label>
                <select
                  value={filters.jobType}
                  onChange={(e) => handleFilterChange('jobType', e.target.value)}
                  className="w-full px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
                >
                  <option value="">All Types</option>
                  <option value="full_time">Full Time</option>
                  <option value="part_time">Part Time</option>
                  <option value="contract">Contract</option>
                  <option value="internship">Internship</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-medium text-gray-700 mb-1">Min Salary</label>
                <input
                  type="number"
                  value={filters.salaryMin}
                  onChange={(e) => handleFilterChange('salaryMin', e.target.value)}
                  placeholder="e.g., 100000"
                  className="w-full px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
                />
              </div>

              <div>
                <label className="block text-xs font-medium text-gray-700 mb-1">Date Posted</label>
                <select
                  value={filters.datePosted}
                  onChange={(e) => handleFilterChange('datePosted', e.target.value)}
                  className="w-full px-2 py-1 border border-gray-300 rounded text-sm focus:ring-1 focus:ring-blue-500 focus:border-blue-500"
                >
                  <option value="">Any Time</option>
                  <option value="today">Today</option>
                  <option value="3days">Last 3 Days</option>
                  <option value="week">Last Week</option>
                  <option value="month">Last Month</option>
                </select>
              </div>
            </div>

            <div className="mt-3 flex items-center gap-4">
              <label className="flex items-center gap-2">
                <input
                  type="checkbox"
                  checked={filters.isRemote === true}
                  onChange={(e) => handleFilterChange('isRemote', e.target.checked ? true : null)}
                  className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                />
                <span className="text-sm text-gray-700">Remote only</span>
              </label>
            </div>
          </div>
        )}

        {/* Results Count */}
        {jobs.length > 0 && (
          <div className="mt-4 text-sm text-gray-600">
            Found {jobs.length} personalized job recommendations
          </div>
        )}
      </div>

      {/* Job List */}
      <div className="flex-1 overflow-y-auto">
        {loading ? (
          <div className="flex items-center justify-center h-64">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          </div>
        ) : jobs.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-64 text-center p-8">
            <Search className="h-12 w-12 text-gray-400 mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No jobs found</h3>
            <p className="text-gray-500 max-w-sm">
              Try adjusting your search criteria or filters to find more opportunities.
            </p>
          </div>
        ) : (
          <div className="divide-y divide-gray-200">
            {jobs.map((job) => (
              <JobCard
                key={job.id}
                job={job}
                isSaved={savedJobs.has(job.id)}
                onSave={() => handleSaveJob(job.id)}
                onClick={() => setSelectedJob(job)}
              />
            ))}
          </div>
        )}
      </div>

      {/* Job Details Modal */}
      {selectedJob && (
        <JobDetailsModal
          job={selectedJob}
          isSaved={savedJobs.has(selectedJob.id)}
          onSave={() => handleSaveJob(selectedJob.id)}
          onClose={() => setSelectedJob(null)}
        />
      )}
    </div>
  )
}

// Job Card Component
interface JobCardProps {
  job: Job
  isSaved: boolean
  onSave: () => void
  onClick: () => void
}

const JobCard: React.FC<JobCardProps> = ({ job, isSaved, onSave, onClick }) => {
  const handleExternalClick = (e: React.MouseEvent) => {
    e.stopPropagation()
    window.open(job.external_url, '_blank')
  }

  const handleSaveClick = (e: React.MouseEvent) => {
    e.stopPropagation()
    onSave()
  }

  return (
    <div
      onClick={onClick}
      className="p-4 hover:bg-white cursor-pointer transition-colors"
    >
      <div className="flex items-start justify-between">
        <div className="flex-1 min-w-0">
          {/* Header */}
          <div className="flex items-start justify-between mb-2">
            <div className="flex-1 min-w-0">
              <h3 className="text-sm font-medium text-gray-900 truncate">
                {job.title}
              </h3>
              <div className="flex items-center gap-2 mt-1">
                <Building2 className="h-4 w-4 text-gray-400" />
                <span className="text-sm text-gray-600">{job.company}</span>
                {job.relevance_score && job.relevance_score > 0.7 && (
                  <div className="flex items-center gap-1 bg-green-100 text-green-800 px-2 py-1 rounded text-xs">
                    <Zap className="h-3 w-3" />
                    Great match
                  </div>
                )}
              </div>
            </div>
            
            <div className="flex items-center gap-1 ml-2">
              <button
                onClick={handleSaveClick}
                className={`p-1 rounded hover:bg-gray-100 ${
                  isSaved ? 'text-blue-600' : 'text-gray-400'
                }`}
                title={isSaved ? 'Remove from saved' : 'Save job'}
              >
                <BookmarkPlus className="h-4 w-4" />
              </button>
              <button
                onClick={handleExternalClick}
                className="p-1 rounded hover:bg-gray-100 text-gray-400"
                title="Open in new tab"
              >
                <ExternalLink className="h-4 w-4" />
              </button>
            </div>
          </div>

          {/* Job Details */}
          <div className="flex flex-wrap items-center gap-4 text-sm text-gray-500 mb-3">
            <div className="flex items-center gap-1">
              <MapPin className="h-3 w-3" />
              <span>{formatLocation(job.location)}</span>
              {job.is_remote && (
                <span className="bg-blue-100 text-blue-800 px-2 py-0.5 rounded text-xs">
                  Remote
                </span>
              )}
            </div>

            {job.salary && (
              <div className="flex items-center gap-1">
                <DollarSign className="h-3 w-3" />
                <span>{formatSalary(job.salary)}</span>
              </div>
            )}

            <div className="flex items-center gap-1">
              <Clock className="h-3 w-3" />
              <span>{getTimeAgo(job.date_posted)}</span>
            </div>

            {job.job_type && (
              <span className="bg-gray-100 text-gray-800 px-2 py-0.5 rounded text-xs">
                {job.job_type}
              </span>
            )}
          </div>

          {/* Description Preview */}
          <p className="text-sm text-gray-600 line-clamp-2">
            {job.description.slice(0, 150)}...
          </p>

          {/* Tags */}
          {job.requirements.length > 0 && (
            <div className="flex flex-wrap gap-1 mt-2">
              {job.requirements.slice(0, 3).map((req, index) => (
                <span
                  key={index}
                  className="inline-block bg-blue-50 text-blue-700 px-2 py-1 rounded text-xs"
                >
                  {req}
                </span>
              ))}
              {job.requirements.length > 3 && (
                <span className="inline-block bg-gray-100 text-gray-600 px-2 py-1 rounded text-xs">
                  +{job.requirements.length - 3} more
                </span>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

// Job Details Modal Component
interface JobDetailsModalProps {
  job: Job
  isSaved: boolean
  onSave: () => void
  onClose: () => void
}

const JobDetailsModal: React.FC<JobDetailsModalProps> = ({
  job,
  isSaved,
  onSave,
  onClose
}) => {
  const handleBackdropClick = (e: React.MouseEvent) => {
    if (e.target === e.currentTarget) {
      onClose()
    }
  }

  const handleApply = () => {
    window.open(job.external_url, '_blank')
  }

  return (
    <div
      className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50"
      onClick={handleBackdropClick}
    >
      <div className="bg-white rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <h2 className="text-xl font-semibold text-gray-900 mb-2">
                {job.title}
              </h2>
              <div className="flex items-center gap-2 text-gray-600">
                <Building2 className="h-4 w-4" />
                <span className="font-medium">{job.company}</span>
                <span>•</span>
                <MapPin className="h-4 w-4" />
                <span>{formatLocation(job.location)}</span>
                {job.is_remote && (
                  <span className="bg-blue-100 text-blue-800 px-2 py-1 rounded text-sm">
                    Remote
                  </span>
                )}
              </div>
            </div>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600 text-xl"
            >
              ×
            </button>
          </div>

          {/* Action Buttons */}
          <div className="flex items-center gap-3 mt-4">
            <button
              onClick={handleApply}
              className="flex-1 bg-blue-600 text-white px-4 py-2 rounded-md font-medium hover:bg-blue-700"
            >
              Apply on {job.source}
            </button>
            <button
              onClick={onSave}
              className={`px-4 py-2 border rounded-md font-medium ${
                isSaved
                  ? 'bg-blue-50 border-blue-300 text-blue-700'
                  : 'border-gray-300 text-gray-700 hover:bg-gray-50'
              }`}
            >
              {isSaved ? 'Saved' : 'Save Job'}
            </button>
          </div>
        </div>

        {/* Content */}
        <div className="p-6">
          {/* Job Details */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
            <div>
              <h3 className="font-medium text-gray-900 mb-2">Job Details</h3>
              <div className="space-y-2 text-sm">
                {job.job_type && (
                  <div className="flex justify-between">
                    <span className="text-gray-600">Type:</span>
                    <span className="text-gray-900">{job.job_type}</span>
                  </div>
                )}
                {job.salary && (
                  <div className="flex justify-between">
                    <span className="text-gray-600">Salary:</span>
                    <span className="text-gray-900">{formatSalary(job.salary)}</span>
                  </div>
                )}
                <div className="flex justify-between">
                  <span className="text-gray-600">Posted:</span>
                  <span className="text-gray-900">{getTimeAgo(job.date_posted)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Source:</span>
                  <span className="text-gray-900 capitalize">{job.source}</span>
                </div>
              </div>
            </div>

            {job.relevance_score && (
              <div>
                <h3 className="font-medium text-gray-900 mb-2">Match Score</h3>
                <div className="flex items-center gap-2">
                  <div className="flex-1 bg-gray-200 rounded-full h-2">
                    <div
                      className="bg-blue-600 h-2 rounded-full"
                      style={{ width: `${job.relevance_score * 100}%` }}
                    ></div>
                  </div>
                  <span className="text-sm font-medium text-gray-900">
                    {Math.round(job.relevance_score * 100)}%
                  </span>
                </div>
              </div>
            )}
          </div>

          {/* Description */}
          <div className="mb-6">
            <h3 className="font-medium text-gray-900 mb-3">Job Description</h3>
            <div className="prose prose-sm max-w-none">
              <p className="text-gray-700 whitespace-pre-wrap">{job.description}</p>
            </div>
          </div>

          {/* Requirements */}
          {job.requirements.length > 0 && (
            <div className="mb-6">
              <h3 className="font-medium text-gray-900 mb-3">Requirements</h3>
              <div className="flex flex-wrap gap-2">
                {job.requirements.map((req, index) => (
                  <span
                    key={index}
                    className="inline-block bg-blue-50 text-blue-700 px-3 py-1 rounded text-sm"
                  >
                    {req}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Benefits */}
          {job.benefits.length > 0 && (
            <div>
              <h3 className="font-medium text-gray-900 mb-3">Benefits</h3>
              <div className="flex flex-wrap gap-2">
                {job.benefits.map((benefit, index) => (
                  <span
                    key={index}
                    className="inline-block bg-green-50 text-green-700 px-3 py-1 rounded text-sm"
                  >
                    {benefit}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default JobRecommendations