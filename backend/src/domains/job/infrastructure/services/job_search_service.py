from datetime import datetime
from typing import List, Optional
import logging
import pandas as pd
from jobspy import scrape_jobs

from ...domain.job_aggregate import JobAggregate, JobLocation, JobSalary
from ...application.dtos.job_dto import JobSearchRequestDTO, JobSearchResponseDTO, JobDTO, JobLocationDTO, JobSalaryDTO

logger = logging.getLogger(__name__)


class JobSearchService:
    """Service for searching jobs using JobSpy integration with Indeed and other job boards"""
    
    def __init__(self):
        self.supported_sites = ['indeed', 'linkedin', 'glassdoor', 'monster']
    
    def _safe_get(self, row, key: str, default=None):
        """Safely get a value from a pandas row, handling NaN values"""
        value = row.get(key, default)
        if pd.isna(value):
            return default
        return value
    
    async def search_jobs(self, search_request: JobSearchRequestDTO) -> JobSearchResponseDTO:
        """Search for jobs using JobSpy library"""
        try:
            # Configure search parameters for JobSpy
            search_params = {
                'site_name': ['indeed'],  # Start with Indeed as our primary source
                'search_term': search_request.query,
                'location': search_request.location or 'United States',
                'results_wanted': min(search_request.results_wanted, 1000),  # JobSpy has ~1000 job limit
                'hours_old': self._convert_date_filter(search_request.date_posted),
                'country_indeed': 'USA'
            }
            
            # Add job type filter if specified
            if search_request.job_type:
                search_params['job_type'] = search_request.job_type
            
            # Add remote work filter
            if search_request.is_remote is True:
                search_params['is_remote'] = True
                
            logger.info(f"Searching jobs with params: {search_params}")
            
            # Perform the job search using JobSpy
            jobs_df = scrape_jobs(**search_params)
            
            if jobs_df is None or jobs_df.empty:
                logger.warning("No jobs found from JobSpy search")
                return JobSearchResponseDTO(
                    jobs=[],
                    total_found=0,
                    search_metadata={"message": "No jobs found"}
                )
            
            # Convert DataFrame to our domain objects
            jobs = []
            for _, row in jobs_df.iterrows():
                try:
                    job_aggregate = self._convert_to_job_aggregate(row)
                    
                    # Filter for software engineering roles if that's what we're looking for
                    if 'software' in search_request.query.lower() or 'developer' in search_request.query.lower():
                        if not job_aggregate.is_software_engineering_role():
                            continue  # Skip non-tech roles
                    
                    job_dto = self._convert_to_dto(job_aggregate)
                    jobs.append(job_dto)
                    
                except Exception as e:
                    logger.warning(f"Error processing job row: {e}")
                    continue
            
            logger.info(f"Successfully processed {len(jobs)} jobs from {len(jobs_df)} raw results")
            
            return JobSearchResponseDTO(
                jobs=jobs,
                total_found=len(jobs),
                search_metadata={
                    "search_term": search_request.query,
                    "location": search_request.location,
                    "raw_results": len(jobs_df),
                    "filtered_results": len(jobs)
                }
            )
            
        except Exception as e:
            logger.error(f"Error in job search: {e}")
            raise Exception(f"Job search failed: {str(e)}")
    
    def _convert_date_filter(self, date_filter: Optional[str]) -> Optional[int]:
        """Convert date filter string to hours for JobSpy"""
        if not date_filter:
            return None
        
        date_mappings = {
            'today': 24,
            '3days': 72,
            'week': 168,
            'month': 720  # ~30 days
        }
        
        return date_mappings.get(date_filter.lower())
    
    def _convert_to_job_aggregate(self, row) -> JobAggregate:
        """Convert JobSpy DataFrame row to JobAggregate"""
        # Parse location
        location_str = self._safe_get(row, 'location', '')
        location_parts = str(location_str).split(', ') if location_str else []
        
        if len(location_parts) >= 2:
            city = location_parts[0]
            state = location_parts[1] if len(location_parts) > 1 else None
        else:
            city = str(location_str) or "Unknown"
            state = None
            
        location = JobLocation(city=city, state=state)
        
        # Parse salary if available
        salary = None
        min_amount = self._safe_get(row, 'min_amount')
        max_amount = self._safe_get(row, 'max_amount')
        
        if min_amount is not None or max_amount is not None:
            salary = JobSalary(
                min_salary=float(min_amount) if min_amount else None,
                max_salary=float(max_amount) if max_amount else None,
                interval=self._safe_get(row, 'interval', 'yearly')
            )
        
        # Parse date posted
        date_posted = self._safe_get(row, 'date_posted')
        if isinstance(date_posted, str):
            try:
                date_posted = datetime.fromisoformat(date_posted.replace('Z', '+00:00'))
            except:
                date_posted = datetime.now()
        elif date_posted is None:
            date_posted = datetime.now()
        
        return JobAggregate.create_from_external(
            title=str(self._safe_get(row, 'title', 'Unknown Title')),
            company=str(self._safe_get(row, 'company', 'Unknown Company')),
            location=location,
            description=str(self._safe_get(row, 'description', '')),
            source=str(self._safe_get(row, 'site', 'indeed')),
            external_url=str(self._safe_get(row, 'job_url', '')),
            date_posted=date_posted,
            job_type=str(self._safe_get(row, 'job_type', '')).replace('_', ' ').title() if self._safe_get(row, 'job_type') else None,
            salary=salary,
            is_remote=bool(self._safe_get(row, 'is_remote', False))
        )
    
    def _convert_to_dto(self, job_aggregate: JobAggregate) -> JobDTO:
        """Convert JobAggregate to JobDTO"""
        location_dto = JobLocationDTO(
            city=job_aggregate.location.city,
            state=job_aggregate.location.state,
            country=job_aggregate.location.country
        )
        
        salary_dto = None
        if job_aggregate.salary:
            salary_dto = JobSalaryDTO(
                min_salary=job_aggregate.salary.min_salary,
                max_salary=job_aggregate.salary.max_salary,
                currency=job_aggregate.salary.currency,
                interval=job_aggregate.salary.interval
            )
        
        return JobDTO(
            id=job_aggregate.id,
            title=job_aggregate.title,
            company=job_aggregate.company,
            location=location_dto,
            description=job_aggregate.description,
            source=job_aggregate.source,
            external_url=job_aggregate.external_url,
            date_posted=job_aggregate.date_posted,
            job_type=job_aggregate.job_type,
            salary=salary_dto,
            benefits=job_aggregate.benefits,
            requirements=job_aggregate.requirements,
            is_remote=job_aggregate.is_remote,
            created_at=job_aggregate.created_at
        )