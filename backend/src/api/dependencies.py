from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer

from ..shared.infrastructure.jwt_service import JWTService, TokenPayload
from ..config.auth import auth_settings

security = HTTPBearer()

# Initialize JWT service
jwt_service = JWTService(secret=auth_settings.jwt_secret, algorithm=auth_settings.jwt_algorithm)


async def get_current_token_payload(token: Annotated[str, Depends(security)]) -> TokenPayload:
    """Extract and validate JWT token, return token payload."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Extract token from HTTPBearer (removes 'Bearer ' prefix)
        token_str = token.credentials
        payload = jwt_service.verify_token(token_str)
        
        if payload is None:
            raise credentials_exception
            
        return payload
    except Exception:
        raise credentials_exception


async def get_current_user_id(payload: Annotated[TokenPayload, Depends(get_current_token_payload)]) -> str:
    """Extract user ID from validated token payload."""
    if not payload.user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User ID not found in token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload.user_id


async def get_current_user_email(payload: Annotated[TokenPayload, Depends(get_current_token_payload)]) -> str:
    """Extract user email from validated token payload."""
    if not payload.email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email not found in token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload.email
