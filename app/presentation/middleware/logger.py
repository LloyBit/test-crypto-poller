"""Middleware для логирования HTTP запросов."""
import logging
import time
import uuid
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware для логирования HTTP запросов и ответов."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        request_id = str(uuid.uuid4())
        start_time = time.time()
        client_ip = request.client.host if request.client else "unknown"

        logger.info(f"{request.method} {request.url.path} - {client_ip} [ID: {request_id}]")

        try:
            response = await call_next(request)
            process_time = time.time() - start_time

            if response.status_code >= 400:
                logger.warning(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.4f}s [ID: {request_id}]")
            else:
                logger.info(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.4f}s [ID: {request_id}]")

            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = str(round(process_time, 4))

            return response

        except Exception as e:
            process_time = time.time() - start_time
            logger.error(f"{request.method} {request.url.path} - ERROR: {type(e).__name__}: {str(e)} - {process_time:.4f}s [ID: {request_id}]")
            raise

