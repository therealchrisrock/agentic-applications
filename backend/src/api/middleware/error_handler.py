import logging
from typing import Callable
from fastapi import Request, Response, HTTPException
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from ...shared.domain.exceptions import DomainException, ValidationException

logger = logging.getLogger(__name__)


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        try:
            response = await call_next(request)
            return response
        except ValidationException as exc:
            logger.warning(f"Validation error: {exc}")
            return JSONResponse(
                status_code=400,
                content={"detail": str(exc), "type": "validation_error"},
            )
        except DomainException as exc:
            logger.warning(f"Domain error: {exc}")
            return JSONResponse(
                status_code=422,
                content={"detail": str(exc), "type": "domain_error"},
            )
        except HTTPException:
            raise
        except Exception as exc:
            logger.error(f"Unexpected error: {exc}", exc_info=True)
            return JSONResponse(
                status_code=500,
                content={"detail": "Internal server error", "type": "internal_error"},
            )
