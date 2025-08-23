import pytest
from httpx import AsyncClient
from uuid import uuid4
import json

from src.api.main import app


class TestAuthEndpoints:
    @pytest.mark.asyncio
    async def test_create_token_success(self):
        """Test successful token creation."""
        user_id = str(uuid4())
        email = "test@example.com"
        name = "Test User"
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/auth/token",
                json={
                    "user_id": user_id,
                    "email": email,
                    "name": name
                }
            )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data
        assert isinstance(data["access_token"], str)
        assert len(data["access_token"]) > 0

    @pytest.mark.asyncio
    async def test_create_token_invalid_user_id(self):
        """Test token creation with invalid user ID."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/auth/token",
                json={
                    "user_id": "invalid-uuid",
                    "email": "test@example.com",
                    "name": "Test User"
                }
            )
        
        assert response.status_code == 400
        data = response.json()
        assert "Invalid user ID format" in data["detail"]

    @pytest.mark.asyncio
    async def test_create_token_without_name(self):
        """Test token creation without optional name."""
        user_id = str(uuid4())
        email = "test@example.com"
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/auth/token",
                json={
                    "user_id": user_id,
                    "email": email
                }
            )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data

    @pytest.mark.asyncio
    async def test_validate_token_success(self):
        """Test successful token validation."""
        # First create a token
        user_id = str(uuid4())
        email = "test@example.com"
        name = "Test User"
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Create token
            create_response = await client.post(
                "/api/v1/auth/token",
                json={
                    "user_id": user_id,
                    "email": email,
                    "name": name
                }
            )
            
            assert create_response.status_code == 200
            token_data = create_response.json()
            access_token = token_data["access_token"]
            
            # Validate token
            validate_response = await client.post(
                "/api/v1/auth/validate",
                json=f"Bearer {access_token}"
            )
            
            assert validate_response.status_code == 200
            validation_data = validate_response.json()
            
            assert validation_data["valid"] is True
            assert validation_data["user_id"] == user_id
            assert validation_data["email"] == email
            assert validation_data["name"] == name
            assert "expires_at" in validation_data

    @pytest.mark.asyncio
    async def test_validate_token_invalid_format(self):
        """Test token validation with invalid authorization format."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/auth/validate",
                json="invalid-format-token"
            )
        
        assert response.status_code == 401
        data = response.json()
        assert "Invalid authorization header format" in data["detail"]

    @pytest.mark.asyncio
    async def test_validate_token_invalid_token(self):
        """Test token validation with invalid token."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/auth/validate",
                json="Bearer invalid.jwt.token"
            )
        
        assert response.status_code == 401
        data = response.json()
        assert "Invalid or expired token" in data["detail"]

    @pytest.mark.asyncio
    async def test_protected_endpoint_with_valid_token(self):
        """Test accessing protected endpoint with valid token."""
        # First create a token
        user_id = str(uuid4())
        email = "test@example.com"
        
        async with AsyncClient(app=app, base_url="http://test") as client:
            # Create token
            create_response = await client.post(
                "/api/v1/auth/token",
                json={
                    "user_id": user_id,
                    "email": email
                }
            )
            
            token_data = create_response.json()
            access_token = token_data["access_token"]
            
            # Access protected endpoint
            response = await client.get(
                "/api/v1/resumes/",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            
            # Should succeed (even if it returns empty list or mock data)
            assert response.status_code in [200, 404]  # 404 if endpoint doesn't exist yet

    @pytest.mark.asyncio
    async def test_protected_endpoint_without_token(self):
        """Test accessing protected endpoint without token."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get("/api/v1/resumes/")
        
        # Should fail with 401 or 422 (depending on FastAPI version)
        assert response.status_code in [401, 422]

    @pytest.mark.asyncio
    async def test_protected_endpoint_with_invalid_token(self):
        """Test accessing protected endpoint with invalid token."""
        async with AsyncClient(app=app, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/resumes/",
                headers={"Authorization": "Bearer invalid.jwt.token"}
            )
        
        assert response.status_code == 401