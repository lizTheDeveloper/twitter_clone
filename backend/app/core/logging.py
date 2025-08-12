"""
Centralized logging configuration for the Twitter Clone backend.

This module provides structured logging using structlog with:
- Console output for development
- File output for production
- JSON formatting for machine readability
- Correlation IDs for request tracking
- Performance timing
- Error tracking with stack traces
"""

import logging
import sys
from pathlib import Path
from typing import Any, Dict

import structlog
from structlog.stdlib import LoggerFactory


def configure_logging(
    log_level: str = "INFO",
    log_file: str | None = None,
    json_format: bool = False,
) -> None:
    """
    Configure structured logging for the application.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional file path for log output
        json_format: Whether to use JSON formatting (recommended for production)
    """
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, log_level.upper()),
    )
    
    # Configure structlog
    processors = [
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]
    
    if json_format:
        processors.append(structlog.processors.JSONRenderer())
    else:
        processors.append(
            structlog.dev.ConsoleRenderer(colors=True, exception_formatter=structlog.dev.default_exception_formatter)
        )
    
    structlog.configure(
        processors=processors,
        context_class=dict,
        logger_factory=LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """
    Get a structured logger instance.
    
    Args:
        name: Logger name (usually __name__)
        
    Returns:
        Configured structured logger
    """
    return structlog.get_logger(name)


class RequestLogger:
    """Context manager for logging request/response cycles with correlation IDs."""
    
    def __init__(self, logger: structlog.stdlib.BoundLogger, request_id: str):
        self.logger = logger.bind(request_id=request_id)
        self.request_id = request_id
        self.start_time: float | None = None
    
    def __enter__(self):
        self.start_time = structlog.processors.TimeStamper(fmt="iso")()
        self.logger.info("Request started", request_id=self.request_id)
        return self.logger
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.start_time:
            duration = structlog.processors.TimeStamper(fmt="iso")() - self.start_time
            if exc_type:
                self.logger.error(
                    "Request failed",
                    request_id=self.request_id,
                    duration=duration,
                    error_type=exc_type.__name__,
                    error_message=str(exc_val),
                )
            else:
                self.logger.info(
                    "Request completed",
                    request_id=self.request_id,
                    duration=duration,
                )


class PerformanceLogger:
    """Utility for logging performance metrics."""
    
    def __init__(self, logger: structlog.stdlib.BoundLogger, operation: str):
        self.logger = logger
        self.operation = operation
        self.start_time: float | None = None
    
    def __enter__(self):
        self.start_time = structlog.processors.TimeStamper(fmt="iso")()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.start_time:
            duration = structlog.processors.TimeStamper(fmt="iso")() - self.start_time
            self.logger.info(
                "Performance metric",
                operation=self.operation,
                duration=duration,
            )


def log_database_query(
    logger: structlog.stdlib.BoundLogger,
    query: str,
    params: Dict[str, Any] | None = None,
    duration: float | None = None,
) -> None:
    """
    Log database query execution.
    
    Args:
        logger: Structured logger instance
        query: SQL query string
        params: Query parameters
        duration: Query execution time in seconds
    """
    log_data = {
        "query": query,
        "duration": duration,
    }
    
    if params:
        log_data["params"] = params
    
    logger.info("Database query executed", **log_data)


def log_api_request(
    logger: structlog.stdlib.BoundLogger,
    method: str,
    path: str,
    status_code: int,
    duration: float,
    user_id: str | None = None,
) -> None:
    """
    Log API request/response.
    
    Args:
        logger: Structured logger instance
        method: HTTP method
        path: Request path
        status_code: HTTP status code
        duration: Request duration in seconds
        user_id: Optional user ID for authenticated requests
    """
    log_data = {
        "method": method,
        "path": path,
        "status_code": status_code,
        "duration": duration,
    }
    
    if user_id:
        log_data["user_id"] = user_id
    
    logger.info("API request", **log_data)


def log_error(
    logger: structlog.stdlib.BoundLogger,
    error: Exception,
    context: Dict[str, Any] | None = None,
) -> None:
    """
    Log an error with context.
    
    Args:
        logger: Structured logger instance
        error: Exception that occurred
        context: Additional context information
    """
    log_data = {
        "error_type": type(error).__name__,
        "error_message": str(error),
    }
    
    if context:
        log_data.update(context)
    
    logger.error("Error occurred", **log_data, exc_info=True)


# Initialize default logging configuration
configure_logging()
