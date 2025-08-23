"""Profile API endpoints."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.shared.infrastructure.database import get_database_session
from .ocr_endpoints import router as ocr_router
from src.shared.infrastructure.schemas import (
    UserProfileResponse,
    UserProfileCreate,
    UserProfileUpdate,
    UserProfileDetailResponse,
    EducationResponse,
    WorkExperienceResponse,
    SkillResponse,
    CertificationResponse
)
from src.domains.profile.infrastructure.repositories.sqlalchemy_profile_repository import SqlAlchemyProfileRepository


router = APIRouter()


def get_profile_repository(session: AsyncSession = Depends(get_database_session)):
    """Get profile repository dependency."""
    return SqlAlchemyProfileRepository(session)


@router.post("/", response_model=UserProfileResponse, status_code=status.HTTP_201_CREATED)
async def create_profile(
    request: UserProfileCreate,
    repository: SqlAlchemyProfileRepository = Depends(get_profile_repository)
):
    """Create a new user profile."""
    from src.domains.profile.domain.profile_aggregate import UserProfile, PersonalInfo
    
    # Create personal info from request
    personal_info = PersonalInfo(
        full_name=request.fullName,
        email=request.email,
        phone_number=request.phoneNumber,
        location=request.location,
        website=request.website,
        linkedin=request.linkedin,
        github=request.github,
        summary=request.summary
    )
    
    # Create profile using domain factory
    profile = UserProfile.create(
        user_id=request.userId,
        personal_info=personal_info
    )
    
    # Save to repository
    await repository.save(profile)
    
    # Return response
    return UserProfileResponse(
        id=str(profile.id),
        userId=profile.user_id,
        fullName=profile.personal_info.full_name,
        email=profile.personal_info.email,
        phoneNumber=profile.personal_info.phone_number,
        location=profile.personal_info.location,
        website=profile.personal_info.website,
        linkedin=profile.personal_info.linkedin,
        github=profile.personal_info.github,
        summary=profile.personal_info.summary,
        completionPercentage=profile.completion_percentage,
        isCompleted=profile.is_completed,
        createdAt=profile.created_at,
        updatedAt=getattr(profile, '_updated_at', profile.created_at)
    )


@router.get("/user/{user_id}", response_model=UserProfileDetailResponse)
async def get_profile_by_user_id(
    user_id: str,
    repository: SqlAlchemyProfileRepository = Depends(get_profile_repository)
):
    """Get user profile by user ID with all related data."""
    profile = await repository.get_by_user_id(user_id)
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )
    
    # Convert education
    education_list = [
        EducationResponse(
            id="",  # Would need to be tracked separately
            profileId=str(profile.id),
            institution=edu.institution,
            degree=edu.degree,
            fieldOfStudy=edu.field_of_study,
            startDate=edu.start_date,
            endDate=edu.end_date,
            isCurrent=edu.is_current,
            description=edu.description,
            gpa=edu.gpa,
            createdAt=profile.created_at,  # Placeholder
            updatedAt=getattr(profile, '_updated_at', profile.created_at)
        )
        for edu in profile.education
    ]
    
    # Convert work experience
    work_experience_list = [
        WorkExperienceResponse(
            id="",  # Would need to be tracked separately
            profileId=str(profile.id),
            company=work.company,
            position=work.position,
            location=work.location,
            startDate=work.start_date,
            endDate=work.end_date,
            isCurrent=work.is_current,
            description=work.description,
            achievements=str(work.achievements) if work.achievements else None,
            createdAt=profile.created_at,
            updatedAt=getattr(profile, '_updated_at', profile.created_at)
        )
        for work in profile.work_experience
    ]
    
    # Convert skills
    skills_list = [
        SkillResponse(
            id="",  # Would need to be tracked separately
            profileId=str(profile.id),
            name=skill.name,
            category=skill.category,
            level=skill.level,
            createdAt=profile.created_at,
            updatedAt=getattr(profile, '_updated_at', profile.created_at)
        )
        for skill in profile.skills
    ]
    
    # Convert certifications
    certifications_list = [
        CertificationResponse(
            id="",  # Would need to be tracked separately
            profileId=str(profile.id),
            name=cert.name,
            issuer=cert.issuer,
            issueDate=cert.issue_date,
            expirationDate=cert.expiration_date,
            credentialId=cert.credential_id,
            credentialUrl=cert.credential_url,
            createdAt=profile.created_at,
            updatedAt=getattr(profile, '_updated_at', profile.created_at)
        )
        for cert in profile.certifications
    ]
    
    return UserProfileDetailResponse(
        id=str(profile.id),
        userId=profile.user_id,
        fullName=profile.personal_info.full_name,
        email=profile.personal_info.email,
        phoneNumber=profile.personal_info.phone_number,
        location=profile.personal_info.location,
        website=profile.personal_info.website,
        linkedin=profile.personal_info.linkedin,
        github=profile.personal_info.github,
        summary=profile.personal_info.summary,
        completionPercentage=profile.completion_percentage,
        isCompleted=profile.is_completed,
        createdAt=profile.created_at,
        updatedAt=getattr(profile, '_updated_at', profile.created_at),
        education=education_list,
        workExperience=work_experience_list,
        skills=skills_list,
        certifications=certifications_list
    )


@router.get("/{profile_id}", response_model=UserProfileDetailResponse)
async def get_profile(
    profile_id: str,
    repository: SqlAlchemyProfileRepository = Depends(get_profile_repository)
):
    """Get profile by profile ID."""
    profile = await repository.get_by_id(profile_id)
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )
    
    # Similar conversion logic as above
    return UserProfileDetailResponse(
        id=str(profile.id),
        userId=profile.user_id,
        fullName=profile.personal_info.full_name,
        email=profile.personal_info.email,
        phoneNumber=profile.personal_info.phone_number,
        location=profile.personal_info.location,
        website=profile.personal_info.website,
        linkedin=profile.personal_info.linkedin,
        github=profile.personal_info.github,
        summary=profile.personal_info.summary,
        completionPercentage=profile.completion_percentage,
        isCompleted=profile.is_completed,
        createdAt=profile.created_at,
        updatedAt=getattr(profile, '_updated_at', profile.created_at),
        education=[],  # Simplified for now
        workExperience=[],
        skills=[],
        certifications=[]
    )


@router.put("/{profile_id}", response_model=UserProfileResponse)
async def update_profile(
    profile_id: str,
    request: UserProfileUpdate,
    repository: SqlAlchemyProfileRepository = Depends(get_profile_repository)
):
    """Update an existing profile."""
    profile = await repository.get_by_id(profile_id)
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )
    
    # Update profile using domain methods
    # This would require implementing update methods in the domain
    # For now, we'll create a new personal info object
    from src.domains.profile.domain.profile_aggregate import PersonalInfo
    
    updated_personal_info = PersonalInfo(
        full_name=request.fullName if request.fullName is not None else profile.personal_info.full_name,
        email=request.email if request.email is not None else profile.personal_info.email,
        phone_number=request.phoneNumber if request.phoneNumber is not None else profile.personal_info.phone_number,
        location=request.location if request.location is not None else profile.personal_info.location,
        website=request.website if request.website is not None else profile.personal_info.website,
        linkedin=request.linkedin if request.linkedin is not None else profile.personal_info.linkedin,
        github=request.github if request.github is not None else profile.personal_info.github,
        summary=request.summary if request.summary is not None else profile.personal_info.summary
    )
    
    # This would require implementing an update method in the domain
    # For now, just save the existing profile
    await repository.save(profile)
    
    return UserProfileResponse(
        id=str(profile.id),
        userId=profile.user_id,
        fullName=updated_personal_info.full_name,
        email=updated_personal_info.email,
        phoneNumber=updated_personal_info.phone_number,
        location=updated_personal_info.location,
        website=updated_personal_info.website,
        linkedin=updated_personal_info.linkedin,
        github=updated_personal_info.github,
        summary=updated_personal_info.summary,
        completionPercentage=profile.completion_percentage,
        isCompleted=profile.is_completed,
        createdAt=profile.created_at,
        updatedAt=getattr(profile, '_updated_at', profile.created_at)
    )


@router.delete("/{profile_id}", response_model=dict)
async def delete_profile(
    profile_id: str,
    repository: SqlAlchemyProfileRepository = Depends(get_profile_repository)
):
    """Delete a profile."""
    profile = await repository.get_by_id(profile_id)
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )
    
    await repository.delete(profile_id)
    
    return {"success": True, "message": "Profile deleted successfully"}


# Include OCR endpoints as subrouter
router.include_router(ocr_router, prefix="/ocr", tags=["ocr"])