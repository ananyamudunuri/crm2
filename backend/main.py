# C:\projects\crm-app\backend\app\main.py
"""
FastAPI main application entry point.
"""

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
import logging
import time
from datetime import datetime

from app.config import settings
from app.database import init_db, db_manager

# Import all routers
from app.api.v1 import customers, affiliations, notes, health, contacts

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup/shutdown events."""
    # Startup
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")

    # Initialize database tables
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.warning(f"Database init skipped: {e}")

    yield

    # Shutdown
    logger.info("Shutting down application...")
    # Dispose database connection pool
    try:
        db_manager.dispose_pool()
        logger.info("Database connection pool disposed")
    except Exception as e:
        logger.warning(f"Error disposing connection pool: {e}")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Customer CRM System with Affiliation and Notes Management",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests"""
    start_time = time.time()

    response = await call_next(request)

    process_time = time.time() - start_time
    logger.info(
        f"{request.method} {request.url.path} - "
        f"Status: {response.status_code} - "
        f"Duration: {process_time:.3f}s"
    )

    response.headers["X-Process-Time"] = str(process_time)
    return response


# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors"""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation error",
            "errors": exc.errors(),
            "body": exc.body
        }
    )


# ============ Database Monitoring Endpoints ============

@app.get("/api/v1/db/pool-status")
async def get_db_pool_status():
    """
    Monitor database connection pool status.
    Returns information about active database connections.
    """
    try:
        status = db_manager.get_pool_status()
        return {
            "status": "success",
            "data": status,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting pool status: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
        )


@app.get("/api/v1/db/health")
async def db_health():
    """
    Detailed database health check with connection pool status.
    Tests database connectivity and returns pool information.
    """
    try:
        # Test database connection
        from sqlalchemy import text
        with db_manager.get_session() as session:
            result = session.execute(text("SELECT 1")).scalar()
        
        # Get pool status
        pool_status = db_manager.get_pool_status()
        
        return {
            "status": "healthy",
            "database": "connected",
            "connection_test": "successful",
            "pool_status": pool_status,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "database": "disconnected",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
        )


@app.post("/api/v1/db/pool-dispose")
async def dispose_db_pool():
    """
    Manually dispose and recycle connection pool.
    Useful for maintenance or when experiencing connection issues.
    """
    try:
        # Dispose existing pool
        db_manager.dispose_pool()
        
        # Reinitialize with current settings
        db_manager.initialize(
            database_url=settings.DATABASE_URL,
            pool_size=settings.DATABASE_POOL_SIZE,
            max_overflow=settings.DATABASE_MAX_OVERFLOW
        )
        
        logger.info("Connection pool recycled successfully")
        return {
            "status": "success",
            "message": "Connection pool recycled successfully",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error recycling connection pool: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
        )


@app.get("/api/v1/db/pool-stats")
async def get_pool_statistics():
    """
    Get detailed connection pool statistics.
    Useful for performance monitoring and debugging.
    """
    try:
        pool_status = db_manager.get_pool_status()
        
        # Calculate additional metrics
        total_connections = pool_status.get('total_connections', 0)
        checked_out = pool_status.get('checked_out_connections', 0)
        checked_in = pool_status.get('checked_in_connections', 0)
        
        utilization_percentage = (checked_out / total_connections * 100) if total_connections > 0 else 0
        
        return {
            "status": "success",
            "data": {
                **pool_status,
                "utilization_percentage": round(utilization_percentage, 2),
                "available_connections": checked_in,
                "in_use_connections": checked_out
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting pool statistics: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
        )


# ============ Application Routes ============

# Include all routers
app.include_router(health.router, prefix=settings.API_V1_PREFIX)
app.include_router(customers.router, prefix=settings.API_V1_PREFIX)
app.include_router(affiliations.router, prefix=settings.API_V1_PREFIX)
app.include_router(notes.router, prefix=settings.API_V1_PREFIX)
app.include_router(contacts.router, prefix=settings.API_V1_PREFIX)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API info"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "health": "/health",
            "api_docs": "/docs",
            "db_pool_status": "/api/v1/db/pool-status",
            "db_health": "/api/v1/db/health"
        }
    }


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint for load balancer"""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "timestamp": datetime.utcnow().isoformat()
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=settings.DEBUG
    )