from jose import jwt
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any

from pydantic import BaseModel


class TokenPayload(BaseModel):
    user_id: str
    email: str
    name: Optional[str] = None
    exp: int
    iat: int
    sub: str


class JWTService:
    def __init__(self, secret: str, algorithm: str = "HS256"):
        self.secret = secret
        self.algorithm = algorithm

    def create_access_token(
        self,
        user_id: str,
        email: str,
        name: Optional[str] = None,
        expires_delta: Optional[timedelta] = None,
    ) -> str:
        """Create a new JWT access token."""
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(hours=24)

        now = datetime.now(timezone.utc)
        
        payload = {
            "user_id": user_id,
            "email": email,
            "name": name,
            "exp": int(expire.timestamp()),
            "iat": int(now.timestamp()),
            "sub": user_id,
        }

        return jwt.encode(payload, self.secret, algorithm=self.algorithm)

    def verify_token(self, token: str) -> Optional[TokenPayload]:
        """Verify and decode a JWT token."""
        try:
            payload = jwt.decode(token, self.secret, algorithms=[self.algorithm])
            return TokenPayload(**payload)
        except jwt.ExpiredSignatureError:
            return None
        except jwt.JWTError:
            return None
        except Exception:
            return None

    def decode_token_payload(self, token: str) -> Optional[Dict[str, Any]]:
        """Decode token payload without verification (for testing)."""
        try:
            return jwt.decode(token, options={"verify_signature": False})
        except Exception:
            return None