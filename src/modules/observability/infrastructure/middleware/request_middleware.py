import time
import uuid

import structlog
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from core.config import Settings
from core.logging.logger import get_logger
from core.logging.request_context import (
    RequestContext,
    reset_request_context,
    set_request_context,
)
from modules.observability.application.services.observability_coordinator import (
    ObservabilityCoordinator,
)
from modules.observability.domain.ports.performance_monitor_port import (
    PerformanceMonitorPort,
)


class RequestContextMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        *,
        settings: Settings,
    ) -> None:
        super().__init__(app)
        self._request_id_header = settings.request_id_header
        self._correlation_id_header = settings.correlation_id_header

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        request_id = request.headers.get(self._request_id_header) or str(uuid.uuid4())
        correlation_id = (
            request.headers.get(self._correlation_id_header) or request_id
        )
        context = RequestContext(
            request_id=request_id,
            correlation_id=correlation_id,
        )
        token = set_request_context(context)
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(
            request_id=request_id,
            correlation_id=correlation_id,
        )
        try:
            response = await call_next(request)
        finally:
            structlog.contextvars.clear_contextvars()
            reset_request_context(token)

        response.headers[self._request_id_header] = request_id
        response.headers[self._correlation_id_header] = correlation_id
        return response


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        *,
        performance_monitor: PerformanceMonitorPort,
    ) -> None:
        super().__init__(app)
        self._performance_monitor = performance_monitor
        self._logger = get_logger("http.request")

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000

        try:
            self._performance_monitor.record_duration(
                "http.request",
                duration_ms,
                tags={
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": str(response.status_code),
                },
            )
        except Exception:
            pass

        self._logger.info(
            "http_request_completed",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=round(duration_ms, 2),
        )
        return response


class ExceptionReportingMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app,
        *,
        observability: ObservabilityCoordinator,
    ) -> None:
        super().__init__(app)
        self._observability = observability

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        try:
            return await call_next(request)
        except Exception as exc:
            self._observability.capture_exception(
                exc,
                context={
                    "path": request.url.path,
                    "method": request.method,
                },
            )
            raise
