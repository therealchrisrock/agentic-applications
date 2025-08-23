import pytest
from unittest.mock import Mock
from uuid import uuid4
from fastapi import HTTPException
from fastapi.security import HTTPBearer

from src.api.dependencies import get_current_token_payload, get_current_user_id, get_current_user_email
from src.shared.infrastructure.jwt_service import TokenPayload


class TestAuthDependencies:
    def setup_method(self):
        self.user_id = uuid4()
        self.email = "test@example.com"
        self.name = "Test User"
        
        # Mock token payload
        self.valid_payload = TokenPayload(
            user_id=str(self.user_id),
            email=self.email,
            name=self.name,
            exp=1234567890,
            iat=1234567890,
            sub=str(self.user_id)
        )

    @pytest.mark.asyncio
    async def test_get_current_token_payload_success(self, mocker):
        """Test successful token payload extraction."""
        # Mock HTTPBearer token
        mock_token = Mock()
        mock_token.credentials = "valid.jwt.token"
        
        # Mock JWT service
        mock_jwt_service = mocker.patch('src.api.dependencies.jwt_service')
        mock_jwt_service.verify_token.return_value = self.valid_payload
        
        result = await get_current_token_payload(mock_token)
        
        assert result == self.valid_payload
        mock_jwt_service.verify_token.assert_called_once_with("valid.jwt.token")

    @pytest.mark.asyncio
    async def test_get_current_token_payload_invalid_token(self, mocker):
        """Test token payload extraction with invalid token."""
        # Mock HTTPBearer token
        mock_token = Mock()
        mock_token.credentials = "invalid.jwt.token"
        
        # Mock JWT service to return None for invalid token
        mock_jwt_service = mocker.patch('src.api.dependencies.jwt_service')
        mock_jwt_service.verify_token.return_value = None
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_token_payload(mock_token)
        
        assert exc_info.value.status_code == 401
        assert "Could not validate credentials" in exc_info.value.detail

    @pytest.mark.asyncio
    async def test_get_current_token_payload_exception(self, mocker):
        """Test token payload extraction with exception."""
        # Mock HTTPBearer token
        mock_token = Mock()
        mock_token.credentials = "error.jwt.token"
        
        # Mock JWT service to raise exception
        mock_jwt_service = mocker.patch('src.api.dependencies.jwt_service')
        mock_jwt_service.verify_token.side_effect = Exception("Token error")
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_token_payload(mock_token)
        
        assert exc_info.value.status_code == 401

    @pytest.mark.asyncio
    async def test_get_current_user_id_success(self):
        """Test successful user ID extraction from payload."""
        result = await get_current_user_id(self.valid_payload)
        
        assert result == self.user_id

    @pytest.mark.asyncio
    async def test_get_current_user_id_invalid_uuid(self):
        """Test user ID extraction with invalid UUID."""
        invalid_payload = TokenPayload(
            user_id="invalid-uuid",
            email=self.email,
            name=self.name,
            exp=1234567890,
            iat=1234567890,
            sub="invalid-uuid"
        )
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user_id(invalid_payload)
        
        assert exc_info.value.status_code == 401
        assert "Invalid user ID in token" in exc_info.value.detail

    @pytest.mark.asyncio
    async def test_get_current_user_email_success(self):
        """Test successful email extraction from payload."""
        result = await get_current_user_email(self.valid_payload)
        
        assert result == self.email

    @pytest.mark.asyncio
    async def test_get_current_user_email_missing(self):
        """Test email extraction when email is missing."""
        payload_without_email = TokenPayload(
            user_id=str(self.user_id),
            email="",  # Empty email
            name=self.name,
            exp=1234567890,
            iat=1234567890,
            sub=str(self.user_id)
        )
        
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user_email(payload_without_email)
        
        assert exc_info.value.status_code == 401
        assert "Email not found in token" in exc_info.value.detail