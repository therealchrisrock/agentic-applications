from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import timedelta

from ...dependencies import jwt_service
from ....config.auth import auth_settings


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenRequest(BaseModel):
    user_id: str
    email: str
    name: Optional[str] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


router = APIRouter()


@router.post("/token", response_model=TokenResponse)
async def create_token(token_request: TokenRequest):
    """Create a JWT token for a user (used by NextAuth.js)."""
    # Accept both UUID and CUID format user IDs (NextAuth.js uses CUIDs)
    user_id = token_request.user_id
    
    expires_delta = timedelta(hours=auth_settings.jwt_access_token_expire_hours)
    access_token = jwt_service.create_access_token(
        user_id=user_id,
        email=token_request.email,
        name=token_request.name,
        expires_delta=expires_delta
    )
    
    return TokenResponse(
        access_token=access_token,
        expires_in=int(expires_delta.total_seconds())
    )


class ValidateTokenRequest(BaseModel):
    authorization: str


@router.post("/validate")
async def validate_token(request: ValidateTokenRequest):
    """Validate a JWT token (used for debugging/testing)."""
    authorization = request.authorization
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format"
        )
    
    token = authorization.split(" ")[1]
    payload = jwt_service.verify_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    return {
        "valid": True,
        "user_id": payload.user_id,
        "email": payload.email,
        "name": payload.name,
        "expires_at": payload.exp
    }