'use client'

import { useState } from 'react'
import { 
  MapPin, 
  DollarSign, 
  Clock, 
  Building2, 
  BookmarkPlus, 
  ExternalLink,
  ChevronRight,
} from 'lucide-react'
import { Button, Badge } from '@agentic-applications/ui'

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
    if (score >= 0.8) return { level: 'Excellent', variant: 'default' as const, icon: '🔥' }
    if (score >= 0.6) return { level: 'Good', variant: 'secondary' as const, icon: '⭐' }
    if (score >= 0.4) return { level: 'Fair', variant: 'outline' as const, icon: '👍' }
    return { level: 'Low', variant: 'outline' as const, icon: '📝' }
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
      className={`bg-card border rounded-lg transition-all duration-200 ${
        onClick || isCompact ? 'cursor-pointer hover:shadow-md hover:border-primary/20' : ''
      } ${isCompact ? 'mb-2' : 'mb-4'}`}
      onClick={handleCardClick}
    >
      {/* Header */}
      <div className={`p-4 ${isCompact && !isExpanded ? 'pb-4' : 'border-b'}`}>
        <div className="flex items-start justify-between">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-2">
              <h3 className="text-base font-semibold truncate">
                {job.title}
              </h3>
              {job.is_remote && (
                <Badge variant="secondary" className="text-xs">
                  Remote
                </Badge>
              )}
            </div>

            <div className="flex items-center gap-2 mb-2">
              <Building2 className="h-4 w-4 text-muted-foreground flex-shrink-0" />
              <span className="text-sm text-muted-foreground truncate">{job.company}</span>
              
              {showMatchScore && matchInfo && (
                <Badge variant={matchInfo.variant} className="text-xs">
                  <span className="mr-1">{matchInfo.icon}</span>
                  {matchInfo.level} match
                </Badge>
              )}
            </div>

            {/* Job metadata */}
            <div className="flex flex-wrap items-center gap-3 text-sm text-muted-foreground">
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
                <Badge variant="outline" className="text-xs">
                  {job.job_type}
                </Badge>
              )}
            </div>
          </div>

          {/* Action buttons */}
          <div className="flex items-start gap-1 ml-3">
            {onSave && (
              <Button
                variant="ghost"
                size="icon"
                onClick={handleSaveClick}
                className={`h-8 w-8 ${
                  isSaved 
                    ? 'text-primary bg-primary/10 hover:bg-primary/20' 
                    : 'text-muted-foreground hover:text-foreground'
                }`}
                title={isSaved ? 'Remove from saved' : 'Save job'}
              >
                <BookmarkPlus className="h-4 w-4" />
              </Button>
            )}
            
            {isCompact && !isExpanded ? (
              <Button variant="ghost" size="icon" className="h-8 w-8">
                <ChevronRight className="h-4 w-4" />
              </Button>
            ) : (
              <Button
                variant="ghost"
                size="icon"
                onClick={handleExternalClick}
                className="h-8 w-8"
                title="Apply on job board"
              >
                <ExternalLink className="h-4 w-4" />
              </Button>
            )}
          </div>
        </div>
      </div>

      {/* Expandable content */}
      {(!isCompact || isExpanded) && (
        <div className="p-4">
          {/* Description */}
          <div className="mb-4">
            <p className="text-sm text-muted-foreground line-clamp-3">
              {job.description.slice(0, 200)}...
            </p>
          </div>

          {/* Requirements/Skills */}
          {job.requirements.length > 0 && (
            <div className="mb-4">
              <h4 className="text-xs font-semibold text-muted-foreground uppercase tracking-wide mb-2">
                Skills Required
              </h4>
              <div className="flex flex-wrap gap-2">
                {job.requirements.slice(0, 5).map((req, index) => (
                  <Badge key={index} variant="secondary" className="text-xs">
                    {req}
                  </Badge>
                ))}
                {job.requirements.length > 5 && (
                  <Badge variant="outline" className="text-xs">
                    +{job.requirements.length - 5} more
                  </Badge>
                )}
              </div>
            </div>
          )}

          {/* Benefits */}
          {job.benefits.length > 0 && (
            <div className="mb-4">
              <h4 className="text-xs font-semibold text-muted-foreground uppercase tracking-wide mb-2">
                Benefits
              </h4>
              <div className="flex flex-wrap gap-2">
                {job.benefits.slice(0, 3).map((benefit, index) => (
                  <Badge key={index} variant="secondary" className="text-xs">
                    {benefit}
                  </Badge>
                ))}
                {job.benefits.length > 3 && (
                  <Badge variant="outline" className="text-xs">
                    +{job.benefits.length - 3} more
                  </Badge>
                )}
              </div>
            </div>
          )}

          {/* Action buttons for expanded view */}
          <div className="flex gap-2 pt-4 border-t">
            <Button
              onClick={handleExternalClick}
              className="flex-1"
            >
              Apply on {job.source}
            </Button>
            {onSave && (
              <Button
                onClick={handleSaveClick}
                variant={isSaved ? "secondary" : "outline"}
              >
                {isSaved ? 'Saved' : 'Save'}
              </Button>
            )}
          </div>
        </div>
      )}

      {/* Match score indicator (bottom) */}
      {showMatchScore && job.relevance_score && job.relevance_score > 0 && (
        <div className="px-4 pb-4">
          <div className="flex items-center justify-between text-xs text-muted-foreground">
            <span>Match Score</span>
            <span className="font-medium">{Math.round(job.relevance_score * 100)}%</span>
          </div>
          <div className="mt-1 w-full bg-muted rounded-full h-1">
            <div
              className={`h-1 rounded-full transition-all duration-300 ${
                job.relevance_score >= 0.8 ? 'bg-green-500' :
                job.relevance_score >= 0.6 ? 'bg-blue-500' :
                job.relevance_score >= 0.4 ? 'bg-yellow-500' :
                'bg-muted-foreground'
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
export type { Job, JobLocation, JobSalary }