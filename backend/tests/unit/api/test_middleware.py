import pytest
import json
from unittest.mock import AsyncMock, MagicMock
from fastapi import Request, Response, HTTPException
from fastapi.responses import JSONResponse

from src.api.middleware.auth import AuthMiddleware
from src.api.middleware.error_handler import ErrorHandlerMiddleware
from src.shared.domain.exceptions import (
    DomainException,
    ValidationException,
    BusinessRuleException,
)


class TestAuthMiddleware:
    """Test cases for AuthMiddleware."""

    @pytest.fixture
    def auth_middleware(self):
        """Create AuthMiddleware instance for testing."""
        app = MagicMock()
        return AuthMiddleware(app)

    @pytest.mark.asyncio
    async def test_auth_middleware_passes_through_request(self, auth_middleware):
        """Test that AuthMiddleware currently passes through all requests."""
        # Mock request and response
        request = MagicMock(spec=Request)
        response = Response("test response", status_code=200)

        # Mock call_next to return the response
        call_next = AsyncMock(return_value=response)

        # Call the middleware
        result = await auth_middleware.dispatch(request, call_next)

        # Verify call_next was called with the request
        call_next.assert_called_once_with(request)

        # Verify the response is returned unchanged
        assert result is response
        assert result.status_code == 200

    @pytest.mark.asyncio
    async def test_auth_middleware_preserves_response_content(self, auth_middleware):
        """Test that AuthMiddleware preserves response content."""
        request = MagicMock(spec=Request)
        expected_content = {"message": "Hello, World!"}
        response = JSONResponse(content=expected_content, status_code=201)

        call_next = AsyncMock(return_value=response)

        result = await auth_middleware.dispatch(request, call_next)

        assert result is response
        assert result.status_code == 201


class TestErrorHandlerMiddleware:
    """Test cases for ErrorHandlerMiddleware."""

    @pytest.fixture
    def error_middleware(self):
        """Create ErrorHandlerMiddleware instance for testing."""
        app = MagicMock()
        return ErrorHandlerMiddleware(app)

    @pytest.mark.asyncio
    async def test_error_middleware_passes_through_successful_request(
        self, error_middleware
    ):
        """Test that ErrorHandlerMiddleware passes through successful requests."""
        request = MagicMock(spec=Request)
        response = Response("success", status_code=200)

        call_next = AsyncMock(return_value=response)

        result = await error_middleware.dispatch(request, call_next)

        call_next.assert_called_once_with(request)
        assert result is response

    @pytest.mark.asyncio
    async def test_error_middleware_handles_validation_exception(
        self, error_middleware
    ):
        """Test that ErrorHandlerMiddleware handles ValidationException."""
        request = MagicMock(spec=Request)

        async def call_next_that_raises(req):
            raise ValidationException("Invalid email format")

        result = await error_middleware.dispatch(request, call_next_that_raises)

        assert isinstance(result, JSONResponse)
        assert result.status_code == 400

        # Check response content
        content = json.loads(result.body.decode())
        assert content["detail"] == "Invalid email format"
        assert content["type"] == "validation_error"

    @pytest.mark.asyncio
    async def test_error_middleware_handles_domain_exception(self, error_middleware):
        """Test that ErrorHandlerMiddleware handles DomainException."""
        request = MagicMock(spec=Request)

        async def call_next_that_raises(req):
            raise BusinessRuleException("Cannot delete user with active orders")

        result = await error_middleware.dispatch(request, call_next_that_raises)

        assert isinstance(result, JSONResponse)
        assert result.status_code == 422

        content = json.loads(result.body.decode())
        assert content["detail"] == "Cannot delete user with active orders"
        assert content["type"] == "domain_error"

    @pytest.mark.asyncio
    async def test_error_middleware_preserves_http_exceptions(self, error_middleware):
        """Test that ErrorHandlerMiddleware lets HTTPExceptions pass through."""
        request = MagicMock(spec=Request)

        async def call_next_that_raises(req):
            raise HTTPException(status_code=404, detail="User not found")

        # HTTPException should be re-raised, not caught
        with pytest.raises(HTTPException) as exc_info:
            await error_middleware.dispatch(request, call_next_that_raises)

        assert exc_info.value.status_code == 404
        assert exc_info.value.detail == "User not found"

    @pytest.mark.asyncio
    async def test_error_middleware_handles_unexpected_exception(
        self, error_middleware
    ):
        """Test that ErrorHandlerMiddleware handles unexpected exceptions."""
        request = MagicMock(spec=Request)

        async def call_next_that_raises(req):
            raise ValueError("Unexpected error")

        result = await error_middleware.dispatch(request, call_next_that_raises)

        assert isinstance(result, JSONResponse)
        assert result.status_code == 500

        content = json.loads(result.body.decode())
        assert content["detail"] == "Internal server error"
        assert content["type"] == "internal_error"

    @pytest.mark.asyncio
    async def test_error_middleware_handles_custom_domain_exception(
        self, error_middleware
    ):
        """Test handling of custom domain exceptions."""
        request = MagicMock(spec=Request)

        class CustomDomainException(DomainException):
            pass

        async def call_next_that_raises(req):
            raise CustomDomainException("Custom domain error")

        result = await error_middleware.dispatch(request, call_next_that_raises)

        assert isinstance(result, JSONResponse)
        assert result.status_code == 422  # DomainException status

        content = json.loads(result.body.decode())
        assert content["detail"] == "Custom domain error"
        assert content["type"] == "domain_error"

    @pytest.mark.asyncio
    async def test_error_middleware_handles_exception_without_message(
        self, error_middleware
    ):
        """Test handling of exceptions without error messages."""
        request = MagicMock(spec=Request)

        async def call_next_that_raises(req):
            raise ValidationException()

        result = await error_middleware.dispatch(request, call_next_that_raises)

        assert isinstance(result, JSONResponse)
        assert result.status_code == 400

        content = json.loads(result.body.decode())
        assert "detail" in content
        assert content["type"] == "validation_error"

    @pytest.mark.asyncio
    async def test_error_middleware_chain_with_auth_middleware(self):
        """Test error handling works when chained with auth middleware."""
        # Create both middlewares
        app = MagicMock()
        error_middleware = ErrorHandlerMiddleware(app)
        auth_middleware = AuthMiddleware(app)

        request = MagicMock(spec=Request)

        # Simulate auth middleware that raises an exception
        async def auth_call_next(req):
            raise ValidationException("Authentication failed")

        # Error middleware should catch the exception from auth middleware
        result = await error_middleware.dispatch(request, auth_call_next)

        assert isinstance(result, JSONResponse)
        assert result.status_code == 400

        content = json.loads(result.body.decode())
        assert content["detail"] == "Authentication failed"
        assert content["type"] == "validation_error"
