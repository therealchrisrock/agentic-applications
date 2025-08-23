import pytest
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from src.shared.infrastructure.jwt_service import JWTService, TokenPayload


class TestJWTService:
    def setup_method(self):
        self.secret = "test-secret-key"
        self.jwt_service = JWTService(self.secret)
        self.user_id = uuid4()
        self.email = "test@example.com"
        self.name = "Test User"

    def test_create_access_token(self):
        """Test token creation with valid parameters."""
        token = self.jwt_service.create_access_token(
            user_id=self.user_id,
            email=self.email,
            name=self.name
        )
        
        assert isinstance(token, str)
        assert len(token) > 0

    def test_verify_valid_token(self):
        """Test verification of a valid token."""
        token = self.jwt_service.create_access_token(
            user_id=self.user_id,
            email=self.email,
            name=self.name
        )
        
        payload = self.jwt_service.verify_token(token)
        
        assert payload is not None
        assert payload.user_id == str(self.user_id)
        assert payload.email == self.email
        assert payload.name == self.name
        assert payload.sub == str(self.user_id)

    def test_verify_invalid_token(self):
        """Test verification of an invalid token."""
        invalid_token = "invalid.jwt.token"
        
        payload = self.jwt_service.verify_token(invalid_token)
        
        assert payload is None

    def test_verify_expired_token(self):
        """Test verification of an expired token."""
        # Create token that expires immediately
        expired_token = self.jwt_service.create_access_token(
            user_id=self.user_id,
            email=self.email,
            expires_delta=timedelta(seconds=-1)  # Already expired
        )
        
        payload = self.jwt_service.verify_token(expired_token)
        
        assert payload is None

    def test_verify_token_with_wrong_secret(self):
        """Test verification with wrong secret."""
        token = self.jwt_service.create_access_token(
            user_id=self.user_id,
            email=self.email,
            name=self.name
        )
        
        wrong_service = JWTService("wrong-secret")
        payload = wrong_service.verify_token(token)
        
        assert payload is None

    def test_token_payload_validation(self):
        """Test TokenPayload model validation."""
        now = datetime.now(timezone.utc)
        exp = int((now + timedelta(hours=1)).timestamp())
        iat = int(now.timestamp())
        
        payload_data = {
            "user_id": str(self.user_id),
            "email": self.email,
            "name": self.name,
            "exp": exp,
            "iat": iat,
            "sub": str(self.user_id)
        }
        
        payload = TokenPayload(**payload_data)
        
        assert payload.user_id == str(self.user_id)
        assert payload.email == self.email
        assert payload.name == self.name
        assert payload.exp == exp
        assert payload.iat == iat

    def test_create_token_without_name(self):
        """Test token creation without optional name field."""
        token = self.jwt_service.create_access_token(
            user_id=self.user_id,
            email=self.email
        )
        
        payload = self.jwt_service.verify_token(token)
        
        assert payload is not None
        assert payload.user_id == str(self.user_id)
        assert payload.email == self.email
        assert payload.name is None

    def test_decode_token_payload(self):
        """Test decoding token payload without verification."""
        token = self.jwt_service.create_access_token(
            user_id=self.user_id,
            email=self.email,
            name=self.name
        )
        
        payload = self.jwt_service.decode_token_payload(token)
        
        assert payload is not None
        assert payload["user_id"] == str(self.user_id)
        assert payload["email"] == self.email
        assert payload["name"] == self.name