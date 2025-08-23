from pydantic import Field
from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    # Database
    database_url: str = Field("sqlite+aiosqlite:///./test.db", env="DATABASE_URL")
    database_echo: bool = Field(False, env="DATABASE_ECHO")

    # Authentication
    secret_key: str = Field("development-secret-key-change-in-production", env="SECRET_KEY")
    algorithm: str = Field("HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(30, env="ACCESS_TOKEN_EXPIRE_MINUTES")

    # LLM Provider Settings
    llm_provider: str = Field("anthropic", env="LLM_PROVIDER")  # openai, anthropic, etc.
    openai_api_key: Optional[str] = Field(None, env="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(None, env="ANTHROPIC_API_KEY")
    
    # LLM Model Configuration
    openai_model: str = Field("gpt-4o-mini", env="OPENAI_MODEL")
    anthropic_model: str = Field("claude-3-5-sonnet-20241022", env="ANTHROPIC_MODEL")
    max_tokens: int = Field(4000, env="MAX_TOKENS")
    temperature: float = Field(0.1, env="TEMPERATURE")

    # LangChain
    langchain_tracing_v2: bool = Field(False, env="LANGCHAIN_TRACING_V2")
    langchain_api_key: Optional[str] = Field(None, env="LANGCHAIN_API_KEY")

    # Application
    debug: bool = Field(False, env="DEBUG")
    cors_origins: str = Field("*", env="CORS_ORIGINS")

    model_config = {
        "env_file": [".env", os.path.join(os.path.dirname(__file__), "..", "..", ".env")],
        "case_sensitive": False, 
        "extra": "ignore"
    }


settings = Settings()


def get_settings() -> Settings:
    """Get application settings."""
    return settings
