from typing import Callable
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from ...shared.infrastructure.jwt_service import JWTService
from ...config.auth import auth_settings


class AuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, jwt_service: JWTService = None):
        super().__init__(app)
        self.jwt_service = jwt_service or JWTService(
            secret=auth_settings.jwt_secret,
            algorithm=auth_settings.jwt_algorithm
        )
        
        # Routes that don't require authentication
        self.public_routes = {
            "/health",
            "/docs",
            "/redoc",
            "/openapi.json",
        }

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Skip authentication for public routes
        if request.url.path in self.public_routes:
            response = await call_next(request)
            return response
            
        # Skip authentication for OPTIONS requests (CORS preflight)
        if request.method == "OPTIONS":
            response = await call_next(request)
            return response

        # Add user context to request state if JWT token is present and valid
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]
            payload = self.jwt_service.verify_token(token)
            if payload:
                request.state.user = payload
        
        # Continue with the request (authentication enforcement happens in dependencies)
        response = await call_next(request)
        return response
