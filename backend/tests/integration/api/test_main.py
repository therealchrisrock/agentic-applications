import pytest
from httpx import AsyncClient
from fastapi.testclient import TestClient

from src.api.main import app


class TestMainApp:
    """Integration tests for the main FastAPI application."""

    def test_app_creation(self):
        """Test that the FastAPI app is created correctly."""
        assert app.title == "Agentic Resume Builder API"
        assert (
            app.description
            == "FastAPI backend for AI-powered resume builder with DDD architecture"
        )
        assert app.version == "0.1.0"
        assert app.docs_url == "/docs"
        assert app.redoc_url == "/redoc"

    def test_health_endpoint_sync(self):
        """Test health check endpoint with sync client."""
        with TestClient(app) as client:
            response = client.get("/health")

            assert response.status_code == 200
            assert response.json() == {"status": "healthy"}

    @pytest.mark.asyncio
    async def test_health_endpoint_async(self):
        """Test health check endpoint with async client."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/health")

            assert response.status_code == 200
            assert response.json() == {"status": "healthy"}

    def test_docs_endpoint_available(self):
        """Test that API documentation endpoints are available."""
        with TestClient(app) as client:
            # Test Swagger UI
            docs_response = client.get("/docs")
            assert docs_response.status_code == 200
            assert "text/html" in docs_response.headers["content-type"]

            # Test ReDoc
            redoc_response = client.get("/redoc")
            assert redoc_response.status_code == 200
            assert "text/html" in redoc_response.headers["content-type"]

    def test_openapi_schema_available(self):
        """Test that OpenAPI schema is available."""
        with TestClient(app) as client:
            response = client.get("/openapi.json")

            assert response.status_code == 200
            schema = response.json()
            assert "openapi" in schema
            assert "info" in schema
            assert schema["info"]["title"] == "Agentic Resume Builder API"

    def test_cors_middleware_configured(self):
        """Test that CORS middleware is properly configured."""
        with TestClient(app) as client:
            # Test preflight request
            response = client.options(
                "/health",
                headers={
                    "Origin": "http://localhost:3000",
                    "Access-Control-Request-Method": "GET",
                },
            )

            # Should allow CORS
            assert response.status_code == 200
            assert "access-control-allow-origin" in response.headers

    def test_api_v1_routes_included(self):
        """Test that API v1 routes are properly included."""
        with TestClient(app) as client:
            # Test that v1 routes are registered (should get 401/403, not 404)
            routes_to_test = [
                "/api/v1/resumes/",
                "/api/v1/templates/",
                "/api/v1/jobs/",
                "/api/v1/ai/personalization/personalize-resume",
                "/api/v1/ai/generation/generate-resume",
                "/api/v1/ai/analysis/analyze-job",
            ]

            for route in routes_to_test:
                response = client.get(route)
                # Should not be 404 (Not Found), indicating route exists
                # Will likely be 403/422 due to missing auth, which is expected
                assert response.status_code != 404


class TestAppMiddleware:
    """Test middleware integration in the app."""

    def test_error_handler_middleware_integration(self):
        """Test that error handler middleware is working."""
        with TestClient(app) as client:
            # This should trigger the error handler middleware
            # since the route doesn't exist
            response = client.get("/nonexistent-route")

            assert response.status_code == 404
            # FastAPI's default 404 handling should work

    def test_auth_middleware_integration(self):
        """Test that auth middleware is integrated."""
        with TestClient(app) as client:
            # Auth middleware should pass through requests
            # (it's currently a pass-through implementation)
            response = client.get("/health")

            assert response.status_code == 200
            assert response.json() == {"status": "healthy"}


class TestAPIRouteStructure:
    """Test the overall API route structure."""

    def test_api_v1_prefix(self):
        """Test that all API routes have the v1 prefix."""
        with TestClient(app) as client:
            # Routes without v1 prefix should not exist
            response = client.get("/resumes/")
            assert response.status_code == 404

            # Routes with v1 prefix should exist (even if they return auth errors)
            response = client.get("/api/v1/resumes/")
            assert response.status_code != 404

    def test_route_tags_in_openapi(self):
        """Test that routes are properly tagged in OpenAPI schema."""
        with TestClient(app) as client:
            response = client.get("/openapi.json")
            schema = response.json()

            # Check that our expected tags exist
            expected_tags = [
                "AI Personalization",
                "AI Generation",
                "AI Analysis",
                "Resumes",
                "Templates",
                "Jobs",
            ]

            # Get all tags from paths
            all_tags = set()
            for path_data in schema.get("paths", {}).values():
                for method_data in path_data.values():
                    if isinstance(method_data, dict) and "tags" in method_data:
                        all_tags.update(method_data["tags"])

            for tag in expected_tags:
                assert tag in all_tags

    @pytest.mark.asyncio
    async def test_concurrent_requests(self):
        """Test that the app can handle concurrent requests."""
        import asyncio

        async def make_request(client):
            return await client.get("/health")

        async with AsyncClient(app=app, base_url="http://test") as client:
            # Make 10 concurrent requests
            tasks = [make_request(client) for _ in range(10)]
            responses = await asyncio.gather(*tasks)

            # All should succeed
            for response in responses:
                assert response.status_code == 200
                assert response.json() == {"status": "healthy"}
