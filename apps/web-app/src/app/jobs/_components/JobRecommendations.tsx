'use client'

import { useState, useEffect } from 'react'
import { Search, MapPin, DollarSign, Filter, X, ChevronDown } from 'lucide-react'
import JobCard from './JobCard'
import type { Job } from './JobCard'
import { Input, Button, Select, SelectContent, SelectItem, SelectTrigger, SelectValue, Checkbox, Card, CardContent, CardHeader, CardTitle, Collapsible, CollapsibleContent, CollapsibleTrigger, Badge, Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@agentic-applications/ui'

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
  const [searchQuery, setSearchQuery] = useState('')
  const [savedJobs, setSavedJobs] = useState(new Set<string>())
  const [selectedJob, setSelectedJob] = useState<Job | null>(null)
  const [showFilters, setShowFilters] = useState(false)
  const [filters, setFilters] = useState<JobFilters>({
    location: '',
    jobType: 'all',
    isRemote: null,
    salaryMin: '',
    datePosted: 'all'
  })

  useEffect(() => {
    fetchJobRecommendations()
    
    // Load saved jobs from localStorage for demo
    try {
      const savedJobsData = localStorage.getItem('saved_jobs')
      if (savedJobsData) {
        const savedJobIds = JSON.parse(savedJobsData)
        setSavedJobs(new Set(savedJobIds))
      }
    } catch (error) {
      console.error('Error loading saved jobs:', error)
    }
  }, [])

  useEffect(() => {
    const timer = setTimeout(() => {
      if (searchQuery || Object.values(filters).some(f => f && f !== 'all')) {
        handleSearch()
      } else {
        fetchJobRecommendations()
      }
    }, 300)

    return () => clearTimeout(timer)
  }, [searchQuery, filters])

  const fetchJobRecommendations = async () => {
    try {
      setLoading(true)
      setError(null)
      
      // For demo purposes, use mock data since backend API is not connected
      // In production, this would connect to the actual job recommendations API
      await new Promise(resolve => setTimeout(resolve, 800)) // Simulate API delay
      setJobs(generateMockJobs())
      
    } catch (err) {
      console.error('Error fetching jobs:', err)
      setError(err instanceof Error ? err.message : 'Failed to load job recommendations')
      setJobs(generateMockJobs()) // Always fall back to mock data
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = async () => {
    if (!searchQuery.trim() && Object.values(filters).every(f => !f || f === 'all')) {
      return
    }

    try {
      setLoading(true)
      setError(null)

      // Simulate search with mock data
      await new Promise(resolve => setTimeout(resolve, 600))
      
      // Filter mock jobs based on search query and filters
      let mockJobs = generateMockJobs()
      
      if (searchQuery) {
        mockJobs = mockJobs.filter(job => 
          job.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
          job.company.toLowerCase().includes(searchQuery.toLowerCase()) ||
          job.description.toLowerCase().includes(searchQuery.toLowerCase())
        )
      }
      
      if (filters.location) {
        mockJobs = mockJobs.filter(job => 
          job.location.city.toLowerCase().includes(filters.location.toLowerCase())
        )
      }
      
      if (filters.jobType !== 'all') {
        mockJobs = mockJobs.filter(job => job.job_type === filters.jobType)
      }
      
      if (filters.isRemote !== null) {
        mockJobs = mockJobs.filter(job => job.is_remote === filters.isRemote)
      }
      
      setJobs(mockJobs)
      
    } catch (err) {
      console.error('Error searching jobs:', err)
      setError(err instanceof Error ? err.message : 'Search failed')
      setJobs(generateMockJobs())
    } finally {
      setLoading(false)
    }
  }

  const handleSaveJob = async (jobId: string) => {
    const newSavedJobs = new Set(savedJobs)
    
    try {
      // For demo purposes, save to localStorage
      // In production, this would sync with the backend API
      if (savedJobs.has(jobId)) {
        newSavedJobs.delete(jobId)
      } else {
        newSavedJobs.add(jobId)
      }
      
      setSavedJobs(newSavedJobs)
      
      // Persist to localStorage for demo
      localStorage.setItem('saved_jobs', JSON.stringify(Array.from(newSavedJobs)))
    } catch (error) {
      console.error('Error saving/unsaving job:', error)
    }
  }

  const clearFilters = () => {
    setFilters({
      location: '',
      jobType: 'all',
      isRemote: null,
      salaryMin: '',
      datePosted: 'all'
    })
    setSearchQuery('')
  }

  const activeFilterCount = Object.values(filters).filter(f => f && f !== 'all').length + (searchQuery ? 1 : 0)

  const generateMockJobs = (): Job[] => [
    {
      id: '1',
      title: 'Senior React Developer',
      company: 'Tech Corp',
      location: { city: 'San Francisco', state: 'CA', country: 'US' },
      description: 'We are looking for a Senior React Developer to join our team and build amazing user experiences. You will work with modern technologies including React 18, Next.js, and TypeScript to create scalable applications.',
      source: 'Indeed',
      external_url: 'https://indeed.com/job1',
      date_posted: '2024-08-22',
      job_type: 'full_time',
      salary: { min_salary: 130000, max_salary: 180000, currency: '$', interval: 'yearly' },
      benefits: ['Health Insurance', 'Remote Work', '401k', 'Stock Options'],
      requirements: ['React', 'TypeScript', 'Node.js', 'GraphQL', 'Next.js'],
      is_remote: true,
      relevance_score: 0.92,
      created_at: '2024-08-22T10:00:00Z'
    },
    {
      id: '2',
      title: 'Full Stack Engineer',
      company: 'StartupXYZ',
      location: { city: 'Austin', state: 'TX', country: 'US' },
      description: 'Join our growing startup as a Full Stack Engineer and help build the next generation platform. Work across the entire stack with React, Python, and AWS.',
      source: 'LinkedIn',
      external_url: 'https://linkedin.com/job2',
      date_posted: '2024-08-21',
      job_type: 'full_time',
      salary: { min_salary: 110000, max_salary: 150000, currency: '$', interval: 'yearly' },
      benefits: ['Stock Options', 'Flexible Hours', 'Health Coverage'],
      requirements: ['JavaScript', 'Python', 'AWS', 'Docker', 'PostgreSQL'],
      is_remote: false,
      relevance_score: 0.78,
      created_at: '2024-08-21T15:30:00Z'
    },
    {
      id: '3',
      title: 'Frontend Developer',
      company: 'Design Studio',
      location: { city: 'New York', state: 'NY', country: 'US' },
      description: 'Creative frontend developer needed to build beautiful, responsive web applications. Experience with modern CSS frameworks and animation libraries preferred.',
      source: 'Indeed',
      external_url: 'https://indeed.com/job3',
      date_posted: '2024-08-20',
      job_type: 'full_time',
      salary: { min_salary: 85000, max_salary: 120000, currency: '$', interval: 'yearly' },
      benefits: ['Creative Environment', 'Learning Budget', 'Flexible PTO'],
      requirements: ['HTML', 'CSS', 'JavaScript', 'React', 'Figma'],
      is_remote: true,
      relevance_score: 0.65,
      created_at: '2024-08-20T09:00:00Z'
    },
    {
      id: '4',
      title: 'Software Engineer - AI/ML',
      company: 'AI Innovations',
      location: { city: 'Seattle', state: 'WA', country: 'US' },
      description: 'Work on cutting-edge AI and machine learning projects. Build scalable ML pipelines and integrate AI models into production systems.',
      source: 'LinkedIn',
      external_url: 'https://linkedin.com/job4',
      date_posted: '2024-08-19',
      job_type: 'full_time',
      salary: { min_salary: 140000, max_salary: 200000, currency: '$', interval: 'yearly' },
      benefits: ['Top-tier Health Insurance', 'Research Time', 'Conference Budget', 'Stock Options'],
      requirements: ['Python', 'TensorFlow', 'PyTorch', 'AWS', 'Docker', 'Kubernetes'],
      is_remote: true,
      relevance_score: 0.85,
      created_at: '2024-08-19T14:00:00Z'
    },
    {
      id: '5',
      title: 'Backend Developer',
      company: 'Enterprise Solutions',
      location: { city: 'Chicago', state: 'IL', country: 'US' },
      description: 'Senior backend developer to work on enterprise-scale applications. Experience with microservices architecture and cloud platforms required.',
      source: 'Indeed',
      external_url: 'https://indeed.com/job5',
      date_posted: '2024-08-18',
      job_type: 'full_time',
      salary: { min_salary: 115000, max_salary: 155000, currency: '$', interval: 'yearly' },
      benefits: ['Health Insurance', 'Retirement Plan', 'Professional Development'],
      requirements: ['Java', 'Spring Boot', 'PostgreSQL', 'Redis', 'Kafka'],
      is_remote: false,
      relevance_score: 0.71,
      created_at: '2024-08-18T11:30:00Z'
    },
    {
      id: '6',
      title: 'DevOps Engineer',
      company: 'Cloud Systems Inc',
      location: { city: 'Denver', state: 'CO', country: 'US' },
      description: 'DevOps Engineer to manage our cloud infrastructure and CI/CD pipelines. Experience with Kubernetes and Infrastructure as Code essential.',
      source: 'LinkedIn',
      external_url: 'https://linkedin.com/job6',
      date_posted: '2024-08-17',
      job_type: 'full_time',
      salary: { min_salary: 120000, max_salary: 165000, currency: '$', interval: 'yearly' },
      benefits: ['Remote Work', 'Health Coverage', 'Learning Stipend'],
      requirements: ['Kubernetes', 'Terraform', 'AWS', 'CI/CD', 'Docker'],
      is_remote: true,
      relevance_score: 0.73,
      created_at: '2024-08-17T13:45:00Z'
    }
  ]

  if (loading && jobs.length === 0) {
    return (
      <div className="p-6">
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
        </div>
      </div>
    )
  }

  return (
    <div className="flex flex-col h-full">
      {/* Search and Filter Header */}
      <div className="sticky top-0 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60 border-b p-4 space-y-4">
        {/* Search Bar */}
        <div className="relative">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            type="text"
            placeholder="Search for jobs, companies, or skills..."
            value={searchQuery}
            onChange={(e: React.ChangeEvent<HTMLInputElement>) => setSearchQuery(e.target.value)}
            className="pl-10 pr-4"
          />
        </div>

        {/* Filter Toggle and Clear */}
        <div className="flex items-center justify-between">
          <Button
            variant="outline"
            size="sm"
            onClick={() => setShowFilters(!showFilters)}
            className="gap-2"
          >
            <Filter className="h-4 w-4" />
            Filters {activeFilterCount > 0 && `(${activeFilterCount})`}
            <ChevronDown className={`h-4 w-4 transition-transform ${showFilters ? 'rotate-180' : ''}`} />
          </Button>
          
          {activeFilterCount > 0 && (
            <Button
              variant="ghost"
              size="sm"
              onClick={clearFilters}
              className="gap-1"
            >
              <X className="h-4 w-4" />
              Clear All
            </Button>
          )}
        </div>

        {/* Active Filters Display */}
        {activeFilterCount > 0 && (
          <div className="flex flex-wrap gap-2">
            {searchQuery && (
              <Badge variant="secondary">
                Search: {searchQuery}
                <X 
                  className="h-3 w-3 ml-1 cursor-pointer" 
                  onClick={() => setSearchQuery('')}
                />
              </Badge>
            )}
            {filters.location && (
              <Badge variant="secondary">
                <MapPin className="h-3 w-3 mr-1" />
                {filters.location}
                <X 
                  className="h-3 w-3 ml-1 cursor-pointer" 
                  onClick={() => setFilters({...filters, location: ''})}
                />
              </Badge>
            )}
            {filters.jobType !== 'all' && (
              <Badge variant="secondary">
                Type: {filters.jobType}
                <X 
                  className="h-3 w-3 ml-1 cursor-pointer" 
                  onClick={() => setFilters({...filters, jobType: 'all'})}
                />
              </Badge>
            )}
            {filters.isRemote !== null && (
              <Badge variant="secondary">
                {filters.isRemote ? 'Remote' : 'On-site'}
                <X 
                  className="h-3 w-3 ml-1 cursor-pointer" 
                  onClick={() => setFilters({...filters, isRemote: null})}
                />
              </Badge>
            )}
            {filters.salaryMin && (
              <Badge variant="secondary">
                <DollarSign className="h-3 w-3 mr-1" />
                ${parseInt(filters.salaryMin).toLocaleString()}+
                <X 
                  className="h-3 w-3 ml-1 cursor-pointer" 
                  onClick={() => setFilters({...filters, salaryMin: ''})}
                />
              </Badge>
            )}
          </div>
        )}

        {/* Filters Panel */}
        <Collapsible open={showFilters} onOpenChange={setShowFilters}>
          <CollapsibleContent>
            <Card>
              <CardContent className="p-4 space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {/* Location */}
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Location</label>
                    <Input
                      placeholder="City, State"
                      value={filters.location}
                      onChange={(e: React.ChangeEvent<HTMLInputElement>) => setFilters({...filters, location: e.target.value})}
                    />
                  </div>

                  {/* Job Type */}
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Job Type</label>
                    <Select value={filters.jobType} onValueChange={(value: string) => setFilters({...filters, jobType: value})}>
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="all">All Types</SelectItem>
                        <SelectItem value="full_time">Full Time</SelectItem>
                        <SelectItem value="part_time">Part Time</SelectItem>
                        <SelectItem value="contract">Contract</SelectItem>
                        <SelectItem value="internship">Internship</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>

                  {/* Salary */}
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Minimum Salary</label>
                    <Input
                      type="number"
                      placeholder="50000"
                      value={filters.salaryMin}
                      onChange={(e: React.ChangeEvent<HTMLInputElement>) => setFilters({...filters, salaryMin: e.target.value})}
                    />
                  </div>
                </div>

                {/* Remote Work & Date Posted */}
                <div className="flex flex-wrap gap-4">
                  <div className="flex items-center space-x-2">
                    <Checkbox
                      id="remote"
                      checked={filters.isRemote === true}
                      onCheckedChange={(checked: boolean) => setFilters({...filters, isRemote: checked ? true : null})}
                    />
                    <label htmlFor="remote" className="text-sm">Remote only</label>
                  </div>

                  <div className="flex items-center space-x-2">
                    <label className="text-sm font-medium">Posted:</label>
                    <Select value={filters.datePosted} onValueChange={(value: string) => setFilters({...filters, datePosted: value})}>
                      <SelectTrigger className="w-32">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="all">Any time</SelectItem>
                        <SelectItem value="today">Today</SelectItem>
                        <SelectItem value="3days">3 days</SelectItem>
                        <SelectItem value="week">1 week</SelectItem>
                        <SelectItem value="month">1 month</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
              </CardContent>
            </Card>
          </CollapsibleContent>
        </Collapsible>
      </div>

      {/* Results */}
      <div className="flex-1 overflow-auto p-4">
        {/* Demo Mode Banner */}
        <Card className="mb-4 border-blue-200 bg-blue-50 dark:border-blue-800 dark:bg-blue-950">
          <CardContent className="p-4">
            <p className="text-blue-700 dark:text-blue-300 text-sm">
              📋 <strong>Demo Mode:</strong> This is a preview of the job search functionality using sample data. 
              In production, this would connect to live job board APIs for real-time job recommendations.
            </p>
          </CardContent>
        </Card>

        {error && (
          <Card className="mb-4 border-destructive">
            <CardContent className="p-4">
              <p className="text-destructive">⚠️ {error}</p>
            </CardContent>
          </Card>
        )}

        <div className="mb-4 text-sm text-muted-foreground">
          Found {jobs.length} job{jobs.length !== 1 ? 's' : ''} 
          {searchQuery && ` for "${searchQuery}"`}
          {activeFilterCount > 1 && ` with ${activeFilterCount - (searchQuery ? 1 : 0)} filter${activeFilterCount > 2 ? 's' : ''}`}
        </div>

        {loading ? (
          <div className="space-y-4">
            {[...Array(3)].map((_, i) => (
              <div key={i} className="bg-muted animate-pulse h-32 rounded-lg"></div>
            ))}
          </div>
        ) : jobs.length === 0 ? (
          <Card>
            <CardContent className="flex flex-col items-center justify-center py-12 text-center">
              <Search className="h-12 w-12 text-muted-foreground mb-4" />
              <h3 className="text-lg font-medium mb-2">No jobs found</h3>
              <p className="text-muted-foreground mb-4 max-w-sm">
                Try adjusting your search terms or filters to find more opportunities.
              </p>
              {activeFilterCount > 0 && (
                <Button onClick={clearFilters} variant="outline">
                  Clear all filters
                </Button>
              )}
            </CardContent>
          </Card>
        ) : (
          <div className="space-y-4">
            {jobs.map((job) => (
              <JobCard
                key={job.id}
                job={job}
                isSaved={savedJobs.has(job.id)}
                onSave={() => handleSaveJob(job.id)}
                onClick={() => setSelectedJob(job)}
                showMatchScore={true}
              />
            ))}
          </div>
        )}
      </div>

      {/* Job Detail Modal */}
      <Dialog open={!!selectedJob} onOpenChange={() => setSelectedJob(null)}>
        <DialogContent className="max-w-2xl max-h-[80vh] overflow-y-auto">
          {selectedJob && (
            <>
              <DialogHeader>
                <DialogTitle className="text-xl">{selectedJob.title}</DialogTitle>
              </DialogHeader>
              <div className="space-y-4">
                <JobCard
                  job={selectedJob}
                  isSaved={savedJobs.has(selectedJob.id)}
                  onSave={() => handleSaveJob(selectedJob.id)}
                  isCompact={false}
                  showMatchScore={true}
                />
              </div>
            </>
          )}
        </DialogContent>
      </Dialog>
    </div>
  )
}

export default JobRecommendations