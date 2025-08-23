#!/usr/bin/env python3
"""
Quick test runner for job board integration features.
Run this to verify that job functionality is working correctly.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_basic_functionality():
    """Test basic job functionality."""
    print("🧪 Testing Job Board Integration Features")
    print("=" * 50)
    
    try:
        # Test 1: Domain Models
        print("1. Testing domain models...")
        from src.domains.job.domain.job_aggregate import JobLocation, JobSalary, JobAggregate
        from datetime import datetime
        
        location = JobLocation(city="San Francisco", state="CA")
        salary = JobSalary(min_salary=120000.0, max_salary=160000.0)
        
        job = JobAggregate.create_from_external(
            title="Senior Python Developer",
            company="Tech Corp",
            location=location,
            description="Build scalable Python applications with Django and React",
            source="indeed",
            external_url="https://indeed.com/job/123",
            date_posted=datetime.now(),
            salary=salary
        )
        
        assert job.is_software_engineering_role()
        assert job.calculate_relevance_score(["python", "django"]) > 0.5
        print("   ✅ Domain models work correctly")
        
        # Test 2: DTOs
        print("2. Testing DTOs...")
        from src.domains.job.application.dtos.job_dto import JobSearchRequestDTO, JobLocationDTO
        
        request = JobSearchRequestDTO(
            query="python developer",
            location="San Francisco, CA",
            results_wanted=25
        )
        assert request.query == "python developer"
        
        location_dto = JobLocationDTO(city="Austin", state="TX")
        assert location_dto.city == "Austin"
        print("   ✅ DTOs work correctly")
        
        # Test 3: Service
        print("3. Testing service...")
        from src.domains.job.infrastructure.services.job_search_service import JobSearchService
        
        service = JobSearchService()
        assert service._convert_date_filter("week") == 168
        assert service._safe_get({"key": "value"}, "key") == "value"
        assert service._safe_get({}, "missing", "default") == "default"
        print("   ✅ Service works correctly")
        
        # Test 4: Query and Handler
        print("4. Testing query and handler...")
        from src.domains.job.application.queries.job_search_query import JobSearchQuery
        from src.domains.job.application.handlers.job_search_handler import JobSearchHandler
        from unittest.mock import Mock
        
        query = JobSearchQuery(query="data scientist", location="Seattle")
        assert query.query == "data scientist"
        assert query.location == "Seattle"
        
        mock_service = Mock()
        handler = JobSearchHandler(mock_service)
        assert handler.job_search_service == mock_service
        print("   ✅ Query and handler work correctly")
        
        print("\n🎉 All job board integration features are working!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_api_availability():
    """Test that job API endpoints are available."""
    print("\n🔌 Testing API Endpoint Availability")
    print("=" * 50)
    
    try:
        # Try to import the job router
        from src.api.v1.jobs.jobs import router
        print("✅ Job API router is available")
        
        # Check if the search endpoint exists
        routes = [route.path for route in router.routes]
        if "/search" in routes:
            print("✅ Job search endpoint is registered")
        else:
            print("⚠️  Job search endpoint not found in routes")
            
        return True
        
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False


def main():
    """Run all tests."""
    print("Job Board Integration Test Suite")
    print("================================\n")
    
    basic_test = test_basic_functionality()
    api_test = test_api_availability()
    
    print("\n" + "=" * 50)
    if basic_test and api_test:
        print("✅ ALL TESTS PASSED - Job board integration is ready!")
        print("\nNext steps:")
        print("1. Start the FastAPI server: uv run python -m src.api.main")
        print("2. Test the endpoint: GET /api/v1/jobs/search?q=software+engineer")
        print("3. Integrate with your browser extension")
        return 0
    else:
        print("❌ Some tests failed - check the output above")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)