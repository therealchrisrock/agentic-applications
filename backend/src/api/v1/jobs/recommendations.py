"""Job recommendations endpoint with personalization based on user profile."""

from fastapi import APIRouter, Depends, Query, HTTPException
from uuid import UUID
from typing import List, Dict, Any, Optional
import logging

from ...dependencies import get_current_user_id
from src.domains.job.application.queries.job_search_query import JobSearchQuery
from src.domains.job.application.handlers.job_search_handler import JobSearchHandler
from src.domains.job.infrastructure.services.job_search_service import JobSearchService
from src.domains.job.application.dtos.job_dto import JobSearchResponseDTO
from src.domains.profile.application.queries.get_profile_query import GetProfileByUserIdQuery
from src.domains.profile.application.handlers.profile_query_handler import ProfileQueryHandler

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
job_search_service = JobSearchService()
job_search_handler = JobSearchHandler(job_search_service)


@router.get("/recommendations", response_model=JobSearchResponseDTO)
async def get_job_recommendations(
    location: Optional[str] = Query(None, description="Preferred job location"),
    job_type: Optional[str] = Query(None, description="Job type (full_time, part_time, contract, internship)"),
    is_remote: Optional[bool] = Query(None, description="Filter for remote jobs only"),
    salary_min: Optional[int] = Query(None, description="Minimum salary expectation"),
    date_posted: Optional[str] = Query(None, description="Date filter (today, 3days, week, month)"),
    results_wanted: int = Query(default=30, le=100, description="Number of recommendations (max 100)"),
    user_id: UUID = Depends(get_current_user_id),
) -> JobSearchResponseDTO:
    """Get personalized job recommendations based on user profile and preferences."""
    try:
        logger.info(f"Getting job recommendations for user {user_id}")
        
        # Step 1: Get user profile to personalize recommendations
        try:
            # TODO: Implement profile query handler integration
            # For now, we'll use default search terms for software engineers
            personalized_query = await _build_personalized_query(user_id, location, job_type, is_remote, salary_min, date_posted, results_wanted)
        except Exception as e:
            logger.warning(f"Could not personalize for user {user_id}: {e}")
            # Fallback to generic software engineering search
            personalized_query = JobSearchQuery(
                query="software engineer developer python javascript react",
                location=location,
                job_type=job_type,
                is_remote=is_remote,
                salary_min=salary_min,
                date_posted=date_posted,
                results_wanted=results_wanted
            )
        
        # Step 2: Execute job search with personalized parameters
        response = await job_search_handler.handle(personalized_query)
        
        # Step 3: Enhance results with personalization scoring
        enhanced_response = await _enhance_with_personalization(response, user_id)
        
        logger.info(f"Job recommendations completed for user {user_id}: {enhanced_response.total_found} recommendations")
        
        return enhanced_response
        
    except Exception as e:
        logger.error(f"Error getting job recommendations for user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get job recommendations: {str(e)}")


async def _build_personalized_query(
    user_id: UUID,
    location: Optional[str],
    job_type: Optional[str],
    is_remote: Optional[bool],
    salary_min: Optional[int],
    date_posted: Optional[str],
    results_wanted: int
) -> JobSearchQuery:
    """Build a personalized job search query based on user profile."""
    
    # Default search terms for software engineers
    base_skills = ["software engineer", "developer", "programmer"]
    
    try:
        # TODO: Get user profile and extract skills/preferences
        # profile = await profile_query_handler.handle(GetProfileByUserIdQuery(user_id=user_id))
        
        # For now, simulate personalized search terms based on common tech skills
        personalized_skills = [
            "python", "javascript", "react", "node.js", "typescript",
            "java", "c++", "golang", "rust", "kotlin",
            "aws", "docker", "kubernetes", "microservices",
            "machine learning", "data science", "ai", "ml"
        ]
        
        # Combine base skills with personalized skills
        search_query = " ".join(base_skills + personalized_skills[:5])  # Limit to avoid too long query
        
        # Use user's preferred location if not specified
        if not location:
            # TODO: Get from user profile
            location = "San Francisco, CA"  # Default for demo
        
        # Use user's salary expectations if not specified
        if not salary_min:
            # TODO: Get from user profile or calculate based on experience
            salary_min = 100000  # Default for software engineers
        
        return JobSearchQuery(
            query=search_query,
            location=location,
            job_type=job_type,
            is_remote=is_remote,
            salary_min=salary_min,
            date_posted=date_posted,
            results_wanted=results_wanted
        )
        
    except Exception as e:
        logger.warning(f"Error building personalized query for user {user_id}: {e}")
        # Fallback to basic software engineering search
        return JobSearchQuery(
            query="software engineer developer",
            location=location,
            job_type=job_type,
            is_remote=is_remote,
            salary_min=salary_min,
            date_posted=date_posted,
            results_wanted=results_wanted
        )


async def _enhance_with_personalization(
    response: JobSearchResponseDTO,
    user_id: UUID
) -> JobSearchResponseDTO:
    """Enhance job search results with personalization scoring and ranking."""
    
    try:
        # TODO: Get user skills and preferences from profile
        user_skills = ["python", "javascript", "react", "aws", "docker"]  # Simulated
        user_experience_level = "senior"  # Simulated
        
        # Calculate personalized relevance scores
        for job in response.jobs:
            try:
                # Base relevance score from job search
                base_score = job.relevance_score or 0.0
                
                # Skill matching score
                skill_score = _calculate_skill_match(job, user_skills)
                
                # Experience level matching score
                experience_score = _calculate_experience_match(job, user_experience_level)
                
                # Location preference score (remote workers prefer remote jobs)
                location_score = _calculate_location_preference(job, user_id)
                
                # Company preference score (based on saved jobs, applications, etc.)
                company_score = _calculate_company_preference(job, user_id)
                
                # Combine scores with weights
                personalized_score = (
                    base_score * 0.3 +           # Base relevance from search
                    skill_score * 0.3 +          # Skill matching
                    experience_score * 0.2 +     # Experience level
                    location_score * 0.1 +       # Location preference
                    company_score * 0.1          # Company preference
                )
                
                # Cap at 1.0
                job.relevance_score = min(personalized_score, 1.0)
                
            except Exception as e:
                logger.warning(f"Error calculating personalized score for job {job.id}: {e}")
                # Keep original score if personalization fails
                continue
        
        # Sort by personalized relevance score (descending)
        response.jobs.sort(key=lambda x: x.relevance_score or 0.0, reverse=True)
        
        # Update metadata to indicate personalization
        response.search_metadata["personalized"] = True
        response.search_metadata["user_id"] = str(user_id)
        
        return response
        
    except Exception as e:
        logger.warning(f"Error enhancing with personalization for user {user_id}: {e}")
        return response


def _calculate_skill_match(job, user_skills: List[str]) -> float:
    """Calculate how well job requirements match user skills."""
    if not user_skills:
        return 0.5  # Neutral score
    
    job_text = (job.title + " " + job.description + " " + " ".join(job.requirements)).lower()
    
    matches = 0
    for skill in user_skills:
        if skill.lower() in job_text:
            matches += 1
    
    return min(matches / len(user_skills), 1.0)


def _calculate_experience_match(job, user_experience_level: str) -> float:
    """Calculate how well job seniority matches user experience level."""
    job_text = (job.title + " " + job.description).lower()
    
    # Define experience level keywords
    level_keywords = {
        "junior": ["junior", "entry", "associate", "intern", "new grad"],
        "mid": ["mid", "intermediate", "experienced", "2-5 years"],
        "senior": ["senior", "lead", "principal", "staff", "architect", "expert", "5+ years"]
    }
    
    job_level = "mid"  # Default
    for level, keywords in level_keywords.items():
        if any(keyword in job_text for keyword in keywords):
            job_level = level
            break
    
    # Score based on match
    if job_level == user_experience_level:
        return 1.0
    elif (job_level == "mid" and user_experience_level in ["junior", "senior"]) or \
         (job_level == "senior" and user_experience_level == "mid"):
        return 0.7
    else:
        return 0.4


def _calculate_location_preference(job, user_id: UUID) -> float:
    """Calculate location preference score."""
    # TODO: Get user's location preferences from profile
    # For now, give higher scores to remote jobs and SF bay area
    
    if job.is_remote:
        return 1.0
    
    location_text = (job.location.city + " " + (job.location.state or "")).lower()
    preferred_locations = ["san francisco", "mountain view", "palo alto", "menlo park", "redwood city"]
    
    if any(loc in location_text for loc in preferred_locations):
        return 0.9
    
    return 0.6


def _calculate_company_preference(job, user_id: UUID) -> float:
    """Calculate company preference based on user history."""
    # TODO: Implement based on:
    # - Previously saved jobs from this company
    # - Previous applications to this company
    # - User's company size preference
    # - User's industry preference
    
    # For now, give slight preference to well-known tech companies
    tech_companies = [
        "google", "apple", "microsoft", "amazon", "facebook", "meta",
        "netflix", "uber", "airbnb", "spotify", "stripe", "openai",
        "anthropic", "github", "gitlab", "docker", "mongodb"
    ]
    
    company_lower = job.company.lower()
    if any(company in company_lower for company in tech_companies):
        return 0.8
    
    return 0.6


@router.get("/saved", response_model=List[Dict[str, Any]])
async def get_saved_jobs(
    user_id: UUID = Depends(get_current_user_id),
) -> List[Dict[str, Any]]:
    """Get user's saved jobs."""
    # TODO: Implement saved jobs functionality
    logger.info(f"Getting saved jobs for user {user_id}")
    
    return [
        {
            "id": "example-job-1",
            "title": "Senior Software Engineer",
            "company": "Example Corp",
            "saved_at": "2024-01-15T10:00:00Z",
            "status": "saved"
        }
    ]


@router.post("/save/{job_id}")
async def save_job(
    job_id: str,
    user_id: UUID = Depends(get_current_user_id),
) -> Dict[str, Any]:
    """Save a job for later."""
    # TODO: Implement save job functionality
    logger.info(f"User {user_id} saving job {job_id}")
    
    return {
        "job_id": job_id,
        "user_id": str(user_id),
        "saved": True,
        "saved_at": "2024-01-15T10:00:00Z"
    }


@router.delete("/save/{job_id}")
async def unsave_job(
    job_id: str,
    user_id: UUID = Depends(get_current_user_id),
) -> Dict[str, Any]:
    """Remove a job from saved list."""
    # TODO: Implement unsave job functionality
    logger.info(f"User {user_id} unsaving job {job_id}")
    
    return {
        "job_id": job_id,
        "user_id": str(user_id),
        "saved": False,
        "unsaved_at": "2024-01-15T10:00:00Z"
    }