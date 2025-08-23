import { useState } from 'react'
import { 
  MapPin, 
  DollarSign, 
  Clock, 
  Building2, 
  BookmarkPlus, 
  ExternalLink, 
  Zap,
  ChevronRight,
  Briefcase,
  Users
} from 'lucide-react'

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

interface JobCardProps {
  job: Job
  isSaved?: boolean
  isCompact?: boolean
  showMatchScore?: boolean
  onSave?: () => void
  onApply?: () => void
  onClick?: () => void
}

const JobCard: React.FC<JobCardProps> = ({
  job,
  isSaved = false,
  isCompact = false,
  showMatchScore = true,
  onSave,
  onApply,
  onClick
}) => {
  const [isExpanded, setIsExpanded] = useState(false)

  const formatSalary = (salary: JobSalary) => {
    const { min_salary, max_salary, currency, interval } = salary
    
    if (min_salary && max_salary) {
      return `${currency} ${min_salary.toLocaleString()} - ${max_salary.toLocaleString()}`
    } else if (min_salary) {
      return `${currency} ${min_salary.toLocaleString()}+`
    } else if (max_salary) {
      return `Up to ${currency} ${max_salary.toLocaleString()}`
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
    if (diffDays < 7) return `${diffDays}d ago`
    if (diffDays < 30) return `${Math.floor(diffDays / 7)}w ago`
    return `${Math.floor(diffDays / 30)}m ago`
  }

  const getMatchLevel = (score?: number | null) => {
    if (!score) return null
    if (score >= 0.8) return { level: 'Excellent', color: 'bg-green-100 text-green-800', icon: '🔥' }
    if (score >= 0.6) return { level: 'Good', color: 'bg-blue-100 text-blue-800', icon: '⭐' }
    if (score >= 0.4) return { level: 'Fair', color: 'bg-yellow-100 text-yellow-800', icon: '👍' }
    return { level: 'Low', color: 'bg-gray-100 text-gray-800', icon: '📝' }
  }

  const handleExternalClick = (e: React.MouseEvent) => {
    e.stopPropagation()
    if (onApply) {
      onApply()
    } else {
      window.open(job.external_url, '_blank')
    }
  }

  const handleSaveClick = (e: React.MouseEvent) => {
    e.stopPropagation()
    onSave?.()
  }

  const handleCardClick = () => {
    if (onClick) {
      onClick()
    } else if (isCompact) {
      setIsExpanded(!isExpanded)
    }
  }

  const matchInfo = getMatchLevel(job.relevance_score)

  return (
    <div
      className={`bg-white border border-gray-200 rounded-lg transition-all duration-200 ${
        onClick || isCompact ? 'cursor-pointer hover:shadow-md hover:border-gray-300' : ''
      } ${isCompact ? 'mb-2' : 'mb-4'}`}
      onClick={handleCardClick}
    >
      {/* Header */}
      <div className={`p-4 ${isCompact && !isExpanded ? 'pb-4' : 'border-b border-gray-100'}`}>
        <div className="flex items-start justify-between">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-2">
              <h3 className="text-base font-semibold text-gray-900 truncate">
                {job.title}
              </h3>
              {job.is_remote && (
                <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                  Remote
                </span>
              )}
            </div>

            <div className="flex items-center gap-2 mb-2">
              <Building2 className="h-4 w-4 text-gray-400 flex-shrink-0" />
              <span className="text-sm text-gray-600 truncate">{job.company}</span>
              
              {showMatchScore && matchInfo && (
                <div className={`inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${matchInfo.color}`}>
                  <span>{matchInfo.icon}</span>
                  <span>{matchInfo.level} match</span>
                </div>
              )}
            </div>

            {/* Job metadata */}
            <div className="flex flex-wrap items-center gap-3 text-sm text-gray-500">
              <div className="flex items-center gap-1">
                <MapPin className="h-3 w-3 flex-shrink-0" />
                <span className="truncate">{formatLocation(job.location)}</span>
              </div>

              {job.salary && (
                <div className="flex items-center gap-1">
                  <DollarSign className="h-3 w-3 flex-shrink-0" />
                  <span className="truncate">{formatSalary(job.salary)}</span>
                </div>
              )}

              <div className="flex items-center gap-1">
                <Clock className="h-3 w-3 flex-shrink-0" />
                <span>{getTimeAgo(job.date_posted)}</span>
              </div>

              {job.job_type && (
                <span className="inline-flex items-center px-2 py-1 rounded-full text-xs bg-gray-100 text-gray-700">
                  {job.job_type}
                </span>
              )}
            </div>
          </div>

          {/* Action buttons */}
          <div className="flex items-start gap-1 ml-3">
            {onSave && (
              <button
                onClick={handleSaveClick}
                className={`p-2 rounded-lg transition-colors ${
                  isSaved 
                    ? 'text-blue-600 bg-blue-50 hover:bg-blue-100' 
                    : 'text-gray-400 hover:text-gray-600 hover:bg-gray-50'
                }`}
                title={isSaved ? 'Remove from saved' : 'Save job'}
              >
                <BookmarkPlus className="h-4 w-4" />
              </button>
            )}
            
            {isCompact && !isExpanded ? (
              <button className="p-2 rounded-lg text-gray-400 hover:text-gray-600 hover:bg-gray-50">
                <ChevronRight className="h-4 w-4" />
              </button>
            ) : (
              <button
                onClick={handleExternalClick}
                className="p-2 rounded-lg text-gray-400 hover:text-gray-600 hover:bg-gray-50"
                title="Apply on job board"
              >
                <ExternalLink className="h-4 w-4" />
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Expandable content */}
      {(!isCompact || isExpanded) && (
        <div className="p-4">
          {/* Description */}
          <div className="mb-4">
            <p className="text-sm text-gray-600 line-clamp-3">
              {job.description.slice(0, 200)}...
            </p>
          </div>

          {/* Requirements/Skills */}
          {job.requirements.length > 0 && (
            <div className="mb-4">
              <h4 className="text-xs font-semibold text-gray-700 uppercase tracking-wide mb-2">
                Skills Required
              </h4>
              <div className="flex flex-wrap gap-2">
                {job.requirements.slice(0, 5).map((req, index) => (
                  <span
                    key={index}
                    className="inline-flex items-center px-2 py-1 rounded-md text-xs font-medium bg-blue-50 text-blue-700"
                  >
                    {req}
                  </span>
                ))}
                {job.requirements.length > 5 && (
                  <span className="inline-flex items-center px-2 py-1 rounded-md text-xs font-medium bg-gray-100 text-gray-600">
                    +{job.requirements.length - 5} more
                  </span>
                )}
              </div>
            </div>
          )}

          {/* Benefits */}
          {job.benefits.length > 0 && (
            <div className="mb-4">
              <h4 className="text-xs font-semibold text-gray-700 uppercase tracking-wide mb-2">
                Benefits
              </h4>
              <div className="flex flex-wrap gap-2">
                {job.benefits.slice(0, 3).map((benefit, index) => (
                  <span
                    key={index}
                    className="inline-flex items-center px-2 py-1 rounded-md text-xs font-medium bg-green-50 text-green-700"
                  >
                    {benefit}
                  </span>
                ))}
                {job.benefits.length > 3 && (
                  <span className="inline-flex items-center px-2 py-1 rounded-md text-xs font-medium bg-gray-100 text-gray-600">
                    +{job.benefits.length - 3} more
                  </span>
                )}
              </div>
            </div>
          )}

          {/* Action buttons for expanded view */}
          <div className="flex gap-2 pt-4 border-t border-gray-100">
            <button
              onClick={handleExternalClick}
              className="flex-1 bg-blue-600 text-white px-4 py-2 rounded-md text-sm font-medium hover:bg-blue-700 transition-colors"
            >
              Apply on {job.source}
            </button>
            {onSave && (
              <button
                onClick={handleSaveClick}
                className={`px-4 py-2 border rounded-md text-sm font-medium transition-colors ${
                  isSaved
                    ? 'bg-blue-50 border-blue-300 text-blue-700 hover:bg-blue-100'
                    : 'border-gray-300 text-gray-700 hover:bg-gray-50'
                }`}
              >
                {isSaved ? 'Saved' : 'Save'}
              </button>
            )}
          </div>
        </div>
      )}

      {/* Match score indicator (bottom) */}
      {showMatchScore && job.relevance_score && job.relevance_score > 0 && (
        <div className="px-4 pb-4">
          <div className="flex items-center justify-between text-xs text-gray-500">
            <span>Match Score</span>
            <span className="font-medium">{Math.round(job.relevance_score * 100)}%</span>
          </div>
          <div className="mt-1 w-full bg-gray-200 rounded-full h-1">
            <div
              className={`h-1 rounded-full transition-all duration-300 ${
                job.relevance_score >= 0.8 ? 'bg-green-500' :
                job.relevance_score >= 0.6 ? 'bg-blue-500' :
                job.relevance_score >= 0.4 ? 'bg-yellow-500' :
                'bg-gray-400'
              }`}
              style={{ width: `${job.relevance_score * 100}%` }}
            />
          </div>
        </div>
      )}
    </div>
  )
}

export default JobCard