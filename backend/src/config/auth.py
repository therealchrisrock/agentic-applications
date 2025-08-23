from pydantic_settings import BaseSettings
from typing import Optional


class AuthSettings(BaseSettings):
    jwt_secret: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_hours: int = 24
    
    model_config = {"env_file": ".env", "env_prefix": "AUTH_", "extra": "ignore"}


auth_settings = AuthSettings()