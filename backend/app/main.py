"""
Main FastAPI application entry point.

This module creates and configures the FastAPI application with
middleware, routes, and event handlers.
"""

import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings
from app.core.logging import get_logger, log_api_request
from app.db.database import check_database_connection
from app.db.redis import check_redis_connection

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    
    Handles startup and shutdown events for the application.
    """
    # Startup
    logger.info("Starting Twitter Clone API", version=settings.app_version, environment=settings.environment)
    
    # Check database connection
    db_connected = await check_database_connection()
    if not db_connected:
        logger.error("Failed to connect to database during startup")
        raise RuntimeError("Database connection failed")
    
    # Check Redis connection (optional for development)
    redis_connected = await check_redis_connection()
    if not redis_connected:
        logger.warning("Redis connection failed - continuing without Redis (some features may be limited)")
        # Don't raise error for development - Redis is optional
    
    logger.info("Application startup completed successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Twitter Clone API")


# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A decentralized social media platform similar to Twitter and Blue Sky",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    openapi_url="/openapi.json" if settings.debug else None,
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods_list,
    allow_headers=settings.cors_allow_headers_list,
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Middleware to log all HTTP requests and responses.
    """
    start_time = time.time()
    
    # Log request
    logger.info(
        "Incoming request",
        method=request.method,
        url=str(request.url),
        client_ip=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    
    # Process request
    response = await call_next(request)
    
    # Calculate duration
    duration = time.time() - start_time
    
    # Log response
    log_api_request(
        logger=logger,
        method=request.method,
        path=str(request.url.path),
        status_code=response.status_code,
        duration=duration,
    )
    
    # Add response headers
    response.headers["X-Response-Time"] = str(duration)
    response.headers["X-Request-ID"] = str(hash(request))
    
    return response


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """
    Handle HTTP exceptions.
    """
    logger.warning(
        "HTTP exception",
        status_code=exc.status_code,
        detail=exc.detail,
        path=str(request.url.path),
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "HTTP error",
            "detail": exc.detail,
            "status_code": exc.status_code,
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handle request validation errors.
    """
    logger.warning(
        "Validation error",
        errors=exc.errors(),
        path=str(request.url.path),
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation error",
            "detail": exc.errors(),
            "status_code": status.HTTP_422_UNPROCESSABLE_ENTITY,
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Handle general exceptions.
    """
    logger.error(
        "Unhandled exception",
        error_type=type(exc).__name__,
        error_message=str(exc),
        path=str(request.url.path),
        exc_info=True,
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "detail": "An unexpected error occurred",
            "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
        },
    )


@app.get("/")
async def root():
    """
    Root endpoint.
    """
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "environment": settings.environment,
        "docs": "/docs" if settings.debug else None,
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint.
    """
    # Check database connection
    db_healthy = await check_database_connection()
    
    # Check Redis connection
    redis_healthy = await check_redis_connection()
    
    # Overall health status
    healthy = db_healthy and redis_healthy
    
    status_code = status.HTTP_200_OK if healthy else status.HTTP_503_SERVICE_UNAVAILABLE
    
    return JSONResponse(
        status_code=status_code,
        content={
            "status": "healthy" if healthy else "unhealthy",
            "timestamp": time.time(),
            "version": settings.app_version,
            "environment": settings.environment,
            "services": {
                "database": "healthy" if db_healthy else "unhealthy",
                "redis": "healthy" if redis_healthy else "unhealthy",
            },
        },
    )


@app.get("/health/detailed")
async def detailed_health_check():
    """
    Detailed health check endpoint with more information.
    """
    # Check database connection
    db_healthy = await check_database_connection()
    
    # Check Redis connection
    redis_healthy = await check_redis_connection()
    
    # Overall health status
    healthy = db_healthy and redis_healthy
    
    status_code = status.HTTP_200_OK if healthy else status.HTTP_503_SERVICE_UNAVAILABLE
    
    return JSONResponse(
        status_code=status_code,
        content={
            "status": "healthy" if healthy else "unhealthy",
            "timestamp": time.time(),
            "version": settings.app_version,
            "environment": settings.environment,
            "debug": settings.debug,
            "services": {
                "database": {
                    "status": "healthy" if db_healthy else "unhealthy",
                    "url": str(settings.database_url).replace(
                        settings.database_url.password, "***" if settings.database_url.password else ""
                    ),
                },
                "redis": {
                    "status": "healthy" if redis_healthy else "unhealthy",
                    "url": str(settings.redis_url).replace(
                        settings.redis_url.password, "***" if settings.redis_url.password else ""
                    ),
                },
            },
            "config": {
                "app_name": settings.app_name,
                "host": settings.host,
                "port": settings.port,
                "cors_origins": settings.cors_origins,
                "log_level": settings.log_level,
            },
        },
    )


# Import and include API routers
from app.api.v1 import api_router
app.include_router(api_router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        log_level=settings.log_level.lower(),
    )
