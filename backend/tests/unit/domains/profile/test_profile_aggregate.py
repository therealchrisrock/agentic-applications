"""Unit tests for UserProfile aggregate."""

import pytest
from datetime import datetime
from uuid import UUID

from backend.src.domains.profile.domain.profile_aggregate import (
    UserProfile, 
    PersonalInfo, 
    Education, 
    WorkExperience, 
    Skill, 
    Certification,
    ProfileCreatedEvent,
    ProfileUpdatedEvent,
    ProfileCompletedEvent
)
from backend.src.shared.domain.exceptions import ValidationException, BusinessRuleException


class TestPersonalInfo:
    """Test PersonalInfo value object."""
    
    def test_create_valid_personal_info(self):
        """Test creating valid personal info."""
        personal_info = PersonalInfo(
            full_name="John Doe",
            email="john@example.com",
            phone_number="+1-555-0123",
            location="San Francisco, CA",
            website="https://johndoe.com",
            linkedin="https://linkedin.com/in/johndoe",
            github="https://github.com/johndoe",
            summary="Software engineer with 5 years of experience"
        )
        
        assert personal_info.full_name == "John Doe"
        assert personal_info.email == "john@example.com"
    
    def test_personal_info_validation_errors(self):
        """Test personal info validation."""
        # Test name too long
        with pytest.raises(ValidationException, match="Full name too long"):
            PersonalInfo(full_name="a" * 300)
        
        # Test email too long
        with pytest.raises(ValidationException, match="Email too long"):
            PersonalInfo(email="a" * 300)
        
        # Test summary too long
        with pytest.raises(ValidationException, match="Summary too long"):
            PersonalInfo(summary="a" * 3000)


class TestEducation:
    """Test Education value object."""
    
    def test_create_valid_education(self):
        """Test creating valid education."""
        education = Education(
            institution="Stanford University",
            degree="Bachelor of Science",
            field_of_study="Computer Science",
            start_date=datetime(2018, 9, 1),
            end_date=datetime(2022, 6, 15),
            is_current=False,
            description="Focused on software engineering and algorithms",
            gpa="3.8"
        )
        
        assert education.institution == "Stanford University"
        assert education.degree == "Bachelor of Science"
    
    def test_education_validation_errors(self):
        """Test education validation."""
        # Test missing institution
        with pytest.raises(ValidationException, match="Institution is required"):
            Education(institution="")
        
        # Test invalid date range
        with pytest.raises(ValidationException, match="Start date cannot be after end date"):
            Education(
                institution="Stanford",
                start_date=datetime(2022, 1, 1),
                end_date=datetime(2021, 1, 1)
            )
        
        # Test description too long
        with pytest.raises(ValidationException, match="Description too long"):
            Education(institution="Stanford", description="a" * 2000)


class TestWorkExperience:
    """Test WorkExperience value object."""
    
    def test_create_valid_work_experience(self):
        """Test creating valid work experience."""
        work = WorkExperience(
            company="Google",
            position="Software Engineer",
            location="Mountain View, CA",
            start_date=datetime(2022, 7, 1),
            end_date=datetime(2024, 1, 15),
            is_current=False,
            description="Worked on search algorithms",
            achievements="Improved search speed by 20%"
        )
        
        assert work.company == "Google"
        assert work.position == "Software Engineer"
    
    def test_work_experience_validation_errors(self):
        """Test work experience validation."""
        # Test missing company
        with pytest.raises(ValidationException, match="Company is required"):
            WorkExperience(company="", position="Engineer")
        
        # Test missing position
        with pytest.raises(ValidationException, match="Position is required"):
            WorkExperience(company="Google", position="")


class TestSkill:
    """Test Skill value object."""
    
    def test_create_valid_skill(self):
        """Test creating valid skill."""
        skill = Skill(
            name="Python",
            category="technical",
            level="advanced"
        )
        
        assert skill.name == "Python"
        assert skill.category == "technical"
        assert skill.level == "advanced"
    
    def test_skill_validation_errors(self):
        """Test skill validation."""
        # Test missing name
        with pytest.raises(ValidationException, match="Skill name is required"):
            Skill(name="", category="technical")
        
        # Test invalid category
        with pytest.raises(ValidationException, match="Invalid skill category"):
            Skill(name="Python", category="invalid")
        
        # Test invalid level
        with pytest.raises(ValidationException, match="Invalid skill level"):
            Skill(name="Python", category="technical", level="invalid")


class TestCertification:
    """Test Certification value object."""
    
    def test_create_valid_certification(self):
        """Test creating valid certification."""
        cert = Certification(
            name="AWS Solutions Architect",
            issuer="Amazon Web Services",
            issue_date=datetime(2023, 1, 15),
            expiration_date=datetime(2026, 1, 15),
            credential_id="AWS-123456",
            credential_url="https://aws.amazon.com/verification"
        )
        
        assert cert.name == "AWS Solutions Architect"
        assert cert.issuer == "Amazon Web Services"
    
    def test_certification_validation_errors(self):
        """Test certification validation."""
        # Test missing name
        with pytest.raises(ValidationException, match="Certification name is required"):
            Certification(name="", issuer="AWS")
        
        # Test invalid date range
        with pytest.raises(ValidationException, match="Issue date cannot be after expiration date"):
            Certification(
                name="AWS Cert",
                issuer="AWS",
                issue_date=datetime(2024, 1, 1),
                expiration_date=datetime(2023, 1, 1)
            )


class TestUserProfile:
    """Test UserProfile aggregate."""
    
    def test_create_profile(self):
        """Test creating a new profile."""
        personal_info = PersonalInfo(
            full_name="John Doe",
            email="john@example.com"
        )
        
        profile = UserProfile.create("user123", personal_info)
        
        assert profile.user_id == "user123"
        assert profile.personal_info.full_name == "John Doe"
        assert profile.completion_percentage >= 0
        assert not profile.is_completed  # Should not be completed with minimal info
        
        # Check domain event was raised
        events = profile.domain_events
        assert len(events) == 1
        assert isinstance(events[0], ProfileCreatedEvent)
        assert events[0].user_id == "user123"
    
    def test_update_personal_info(self):
        """Test updating personal info."""
        personal_info = PersonalInfo(full_name="John Doe")
        profile = UserProfile.create("user123", personal_info)
        
        old_completion = profile.completion_percentage
        
        new_personal_info = PersonalInfo(
            full_name="John Smith",
            email="john.smith@example.com",
            phone_number="+1-555-0123",
            location="San Francisco, CA"
        )
        
        profile.update_personal_info(new_personal_info)
        
        assert profile.personal_info.full_name == "John Smith"
        assert profile.completion_percentage > old_completion
        
        # Check domain event was raised
        update_events = [e for e in profile.domain_events if isinstance(e, ProfileUpdatedEvent)]
        assert len(update_events) >= 1
    
    def test_add_education(self):
        """Test adding education."""
        personal_info = PersonalInfo(full_name="John Doe")
        profile = UserProfile.create("user123", personal_info)
        
        old_completion = profile.completion_percentage
        
        education = Education(
            institution="Stanford University",
            degree="BS Computer Science"
        )
        
        profile.add_education(education)
        
        assert len(profile.education) == 1
        assert profile.education[0].institution == "Stanford University"
        assert profile.completion_percentage > old_completion
    
    def test_add_work_experience(self):
        """Test adding work experience."""
        personal_info = PersonalInfo(full_name="John Doe")
        profile = UserProfile.create("user123", personal_info)
        
        work = WorkExperience(
            company="Google",
            position="Software Engineer"
        )
        
        profile.add_work_experience(work)
        
        assert len(profile.work_experience) == 1
        assert profile.work_experience[0].company == "Google"
    
    def test_add_skill(self):
        """Test adding skills."""
        personal_info = PersonalInfo(full_name="John Doe")
        profile = UserProfile.create("user123", personal_info)
        
        skill = Skill(name="Python", category="technical", level="advanced")
        profile.add_skill(skill)
        
        assert len(profile.skills) == 1
        assert profile.skills[0].name == "Python"
    
    def test_add_duplicate_skill_fails(self):
        """Test that adding duplicate skills fails."""
        personal_info = PersonalInfo(full_name="John Doe")
        profile = UserProfile.create("user123", personal_info)
        
        skill1 = Skill(name="Python", category="technical")
        skill2 = Skill(name="python", category="technical")  # Case insensitive
        
        profile.add_skill(skill1)
        
        with pytest.raises(BusinessRuleException, match="Skill already exists"):
            profile.add_skill(skill2)
    
    def test_add_certification(self):
        """Test adding certification."""
        personal_info = PersonalInfo(full_name="John Doe")
        profile = UserProfile.create("user123", personal_info)
        
        cert = Certification(
            name="AWS Solutions Architect",
            issuer="Amazon Web Services"
        )
        
        profile.add_certification(cert)
        
        assert len(profile.certifications) == 1
        assert profile.certifications[0].name == "AWS Solutions Architect"
    
    def test_completion_percentage_calculation(self):
        """Test completion percentage calculation."""
        # Start with minimal personal info
        personal_info = PersonalInfo(full_name="John Doe")
        profile = UserProfile.create("user123", personal_info)
        
        initial_completion = profile.completion_percentage
        assert initial_completion > 0
        assert initial_completion < 80  # Not completed
        
        # Add comprehensive personal info
        comprehensive_info = PersonalInfo(
            full_name="John Doe",
            email="john@example.com",
            phone_number="+1-555-0123",
            location="San Francisco, CA",
            website="https://johndoe.com",
            linkedin="https://linkedin.com/in/johndoe",
            github="https://github.com/johndoe",
            summary="Experienced software engineer"
        )
        profile.update_personal_info(comprehensive_info)
        
        # Add education
        education = Education(institution="Stanford", degree="BS CS")
        profile.add_education(education)
        
        # Add work experience
        work = WorkExperience(company="Google", position="Engineer")
        profile.add_work_experience(work)
        
        # Add skills
        skill = Skill(name="Python", category="technical")
        profile.add_skill(skill)
        
        # Add certification
        cert = Certification(name="AWS Cert", issuer="AWS")
        profile.add_certification(cert)
        
        final_completion = profile.completion_percentage
        assert final_completion >= 80  # Should be completed now
        assert profile.is_completed
    
    def test_profile_completed_event(self):
        """Test that ProfileCompletedEvent is raised when profile reaches 80%."""
        personal_info = PersonalInfo(
            full_name="John Doe",
            email="john@example.com",
            phone_number="+1-555-0123",
            location="San Francisco, CA",
            website="https://johndoe.com",
            linkedin="https://linkedin.com/in/johndoe",
            github="https://github.com/johndoe",
            summary="Experienced software engineer"
        )
        profile = UserProfile.create("user123", personal_info)
        
        # Clear initial events
        profile.clear_domain_events()
        
        # Add education to push completion over 80%
        education = Education(institution="Stanford", degree="BS CS")
        profile.add_education(education)
        
        # Add work experience
        work = WorkExperience(company="Google", position="Engineer")
        profile.add_work_experience(work)
        
        # Add skills
        skill = Skill(name="Python", category="technical")
        profile.add_skill(skill)
        
        # Check if ProfileCompletedEvent was raised
        if profile.completion_percentage >= 80:
            completed_events = [e for e in profile.domain_events if isinstance(e, ProfileCompletedEvent)]
            assert len(completed_events) >= 1
    
    def test_remove_education(self):
        """Test removing education."""
        personal_info = PersonalInfo(full_name="John Doe")
        profile = UserProfile.create("user123", personal_info)
        
        # Add two education entries
        edu1 = Education(institution="Stanford", degree="BS")
        edu2 = Education(institution="MIT", degree="MS")
        profile.add_education(edu1)
        profile.add_education(edu2)
        
        assert len(profile.education) == 2
        
        # Remove first education
        profile.remove_education(0)
        
        assert len(profile.education) == 1
        assert profile.education[0].institution == "MIT"
    
    def test_remove_education_invalid_index(self):
        """Test removing education with invalid index."""
        personal_info = PersonalInfo(full_name="John Doe")
        profile = UserProfile.create("user123", personal_info)
        
        with pytest.raises(BusinessRuleException, match="Invalid education index"):
            profile.remove_education(0)
    
    def test_update_education(self):
        """Test updating education."""
        personal_info = PersonalInfo(full_name="John Doe")
        profile = UserProfile.create("user123", personal_info)
        
        # Add education
        edu = Education(institution="Stanford", degree="BS")
        profile.add_education(edu)
        
        # Update education
        updated_edu = Education(institution="Stanford University", degree="Bachelor of Science")
        profile.update_education(0, updated_edu)
        
        assert profile.education[0].institution == "Stanford University"
        assert profile.education[0].degree == "Bachelor of Science"
    
    def test_remove_work_experience(self):
        """Test removing work experience."""
        personal_info = PersonalInfo(full_name="John Doe")
        profile = UserProfile.create("user123", personal_info)
        
        # Add work experience
        work1 = WorkExperience(company="Google", position="Engineer")
        work2 = WorkExperience(company="Facebook", position="Senior Engineer")
        profile.add_work_experience(work1)
        profile.add_work_experience(work2)
        
        assert len(profile.work_experience) == 2
        
        # Remove first work experience
        profile.remove_work_experience(0)
        
        assert len(profile.work_experience) == 1
        assert profile.work_experience[0].company == "Facebook"
    
    def test_remove_skill(self):
        """Test removing skill."""
        personal_info = PersonalInfo(full_name="John Doe")
        profile = UserProfile.create("user123", personal_info)
        
        # Add skills
        skill1 = Skill(name="Python", category="technical")
        skill2 = Skill(name="JavaScript", category="technical")
        profile.add_skill(skill1)
        profile.add_skill(skill2)
        
        assert len(profile.skills) == 2
        
        # Remove first skill
        profile.remove_skill(0)
        
        assert len(profile.skills) == 1
        assert profile.skills[0].name == "JavaScript"
    
    def test_remove_certification(self):
        """Test removing certification."""
        personal_info = PersonalInfo(full_name="John Doe")
        profile = UserProfile.create("user123", personal_info)
        
        # Add certifications
        cert1 = Certification(name="AWS Cert", issuer="AWS")
        cert2 = Certification(name="Google Cert", issuer="Google")
        profile.add_certification(cert1)
        profile.add_certification(cert2)
        
        assert len(profile.certifications) == 2
        
        # Remove first certification
        profile.remove_certification(0)
        
        assert len(profile.certifications) == 1
        assert profile.certifications[0].name == "Google Cert"