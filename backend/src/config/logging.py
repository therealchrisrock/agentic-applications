import logging
import sys
from typing import Dict, Any

from .settings import settings


def configure_logging() -> None:
    """Configure application logging."""

    log_level = logging.DEBUG if settings.debug else logging.INFO

    # Configure root logger
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
        ],
    )

    # Configure specific loggers
    loggers_config: Dict[str, Dict[str, Any]] = {
        "uvicorn": {"level": logging.INFO},
        "uvicorn.error": {"level": logging.INFO},
        "uvicorn.access": {
            "level": logging.WARNING if not settings.debug else logging.INFO
        },
        "sqlalchemy.engine": {
            "level": logging.WARNING if not settings.database_echo else logging.INFO
        },
        "sqlalchemy.pool": {"level": logging.WARNING},
        "alembic": {"level": logging.INFO},
    }

    for logger_name, config in loggers_config.items():
        logger = logging.getLogger(logger_name)
        logger.setLevel(config["level"])

    # Suppress noisy third-party loggers
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
