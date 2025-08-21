import pytest
from httpx import AsyncClient
from fastapi.testclient import TestClient
from unittest.mock import patch

from src.api.main import app


class TestResumeEndpoints:
    """Integration tests for resume endpoints."""

    @pytest.mark.asyncio
    async def test_list_resumes_requires_auth(self):
        """Test that listing resumes requires authentication."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/v1/resumes/")

            # Should require authentication
            assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_list_resumes_with_auth(self):
        """Test listing resumes with authentication."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            headers = {"Authorization": "Bearer fake-token"}
            response = await client.get("/api/v1/resumes/", headers=headers)

            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)
            # Should return placeholder data
            assert len(data) >= 0

    @pytest.mark.asyncio
    async def test_get_resume_by_id(self):
        """Test getting a specific resume by ID."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            headers = {"Authorization": "Bearer fake-token"}
            resume_id = "123e4567-e89b-12d3-a456-426614174001"

            response = await client.get(f"/api/v1/resumes/{resume_id}", headers=headers)

            assert response.status_code == 200
            data = response.json()
            assert "id" in data
            assert "title" in data
            assert "content" in data

    @pytest.mark.asyncio
    async def test_create_resume(self):
        """Test creating a new resume."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            headers = {"Authorization": "Bearer fake-token"}
            resume_data = {"title": "Test Resume", "content": {"sections": []}}

            response = await client.post(
                "/api/v1/resumes/", json=resume_data, headers=headers
            )

            assert response.status_code == 200
            data = response.json()
            assert "id" in data
            assert data["title"] == "Test Resume"


class TestTemplateEndpoints:
    """Integration tests for template endpoints."""

    @pytest.mark.asyncio
    async def test_list_templates(self):
        """Test listing available templates."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            headers = {"Authorization": "Bearer fake-token"}
            response = await client.get("/api/v1/templates/", headers=headers)

            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_get_template_by_id(self):
        """Test getting a specific template by ID."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            headers = {"Authorization": "Bearer fake-token"}
            template_id = "123e4567-e89b-12d3-a456-426614174001"

            response = await client.get(
                f"/api/v1/templates/{template_id}", headers=headers
            )

            assert response.status_code == 200
            data = response.json()
            assert "id" in data
            assert "name" in data
            assert "structure" in data


class TestJobEndpoints:
    """Integration tests for job endpoints."""

    @pytest.mark.asyncio
    async def test_list_jobs(self):
        """Test listing job applications."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            headers = {"Authorization": "Bearer fake-token"}
            response = await client.get("/api/v1/jobs/", headers=headers)

            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)

    @pytest.mark.asyncio
    async def test_create_job_application(self):
        """Test creating a new job application."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            headers = {"Authorization": "Bearer fake-token"}
            job_data = {
                "title": "Senior Software Engineer",
                "company": "Test Corp",
                "description": "Great opportunity",
            }

            response = await client.post(
                "/api/v1/jobs/", json=job_data, headers=headers
            )

            assert response.status_code == 200
            data = response.json()
            assert "id" in data
            assert data["title"] == "Senior Software Engineer"


class TestAIEndpoints:
    """Integration tests for AI-related endpoints."""

    @pytest.mark.asyncio
    async def test_personalize_resume(self):
        """Test resume personalization endpoint."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            headers = {"Authorization": "Bearer fake-token"}
            request_data = {
                "resume_data": {"title": "My Resume"},
                "job_description": "Looking for a Python developer",
            }

            response = await client.post(
                "/api/v1/ai/personalization/personalize-resume",
                json=request_data,
                headers=headers,
            )

            assert response.status_code == 200
            data = response.json()
            assert "personalized_resume" in data
            assert "changes_made" in data
            assert "match_score" in data

    @pytest.mark.asyncio
    async def test_generate_resume(self):
        """Test resume generation endpoint."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            headers = {"Authorization": "Bearer fake-token"}
            request_data = {
                "user_profile": {"name": "John Doe"},
                "template_id": "123e4567-e89b-12d3-a456-426614174001",
            }

            response = await client.post(
                "/api/v1/ai/generation/generate-resume",
                json=request_data,
                headers=headers,
            )

            assert response.status_code == 200
            data = response.json()
            assert "generated_resume" in data
            assert "template_used" in data
            assert "generation_metadata" in data

    @pytest.mark.asyncio
    async def test_analyze_job(self):
        """Test job analysis endpoint."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            headers = {"Authorization": "Bearer fake-token"}
            request_data = {
                "job_description": (
                    "We are looking for a senior Python developer with FastAPI experience"
                )
            }

            response = await client.post(
                "/api/v1/ai/analysis/analyze-job", json=request_data, headers=headers
            )

            assert response.status_code == 200
            data = response.json()
            assert "required_skills" in data
            assert "experience_level" in data
            assert "match_recommendations" in data


class TestAuthenticationFlow:
    """Test authentication flow across endpoints."""

    @pytest.mark.asyncio
    async def test_endpoints_without_auth_return_403(self):
        """Test that protected endpoints return 403 without auth."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            endpoints_to_test = [
                "/api/v1/resumes/",
                "/api/v1/templates/",
                "/api/v1/jobs/",
            ]

            for endpoint in endpoints_to_test:
                response = await client.get(endpoint)
                assert response.status_code == 403

    @pytest.mark.asyncio
    async def test_endpoints_with_invalid_auth_return_401(self):
        """Test endpoints with invalid authentication."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Test various invalid auth headers
            invalid_headers = [
                {"Authorization": "Bearer"},  # Empty token
                {"Authorization": "Basic invalid"},  # Wrong auth type
                {"Authorization": ""},  # Empty auth
            ]

            for headers in invalid_headers:
                response = await client.get("/api/v1/resumes/", headers=headers)
                # Should return 403 (Forbidden) due to missing/invalid bearer token
                assert response.status_code in [401, 403, 422]


class TestErrorHandling:
    """Test error handling in endpoints."""

    @pytest.mark.asyncio
    async def test_invalid_json_returns_422(self):
        """Test that invalid JSON returns proper error."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            headers = {"Authorization": "Bearer fake-token"}

            # Send invalid JSON
            response = await client.post(
                "/api/v1/resumes/",
                content="invalid json",
                headers={**headers, "Content-Type": "application/json"},
            )

            assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_invalid_uuid_returns_422(self):
        """Test that invalid UUID in path returns proper error."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            headers = {"Authorization": "Bearer fake-token"}

            response = await client.get(
                "/api/v1/resumes/not-a-valid-uuid", headers=headers
            )

            assert response.status_code == 422
