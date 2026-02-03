from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import logging
from contextlib import asynccontextmanager
from datetime import datetime
from src.core.config import settings
from src.core.logging import logger, setup_logging
from src.domain.models import SearchResponse, SferaResponse
from src.api.v1.endpoints import router as api_router
from pathlib import Path
import os

@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info(f"Starting {settings.SERVICE_NAME} {settings.VERSION}")

    log_file = Path("src/logs/sfera_phone_service.log")
    main_pid = os.getpid()  # Record the worker PID

    try:
        yield
    finally:
        logger.info(f"Shutting down {settings.SERVICE_NAME}")
        if not settings.KEEP:
            # Only ONE worker should delete the file
            if os.getpid() == main_pid:
                try:
                    if log_file.exists():
                        log_file.unlink()
                        logger.info("Log file deleted during shutdown.")
                except Exception as e:
                    logger.error(f"Failed to delete log file: {e}")
        else:
            logger.info("Log file Kept during shutdown.")
            pass

# Create FastAPI application
app = FastAPI(
    title=settings.SERVICE_NAME,
    description="This service provides comprehensive phone number parsing and enrichment capabilities",
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

prefix_value =  f"/api/{settings.VERSION_NO_VALUE}"
# Include API routes
app.include_router(api_router, prefix=prefix_value)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Global exception handler: {str(exc)}")
    
    # For search endpoints, return 200 with error in body
    if f"{prefix_value}/search" in request.url.path:
        error_response = SearchResponse(
            results=[SferaResponse(
                headers={"sender": settings.SERVICE_NAME},
                body={"error": "Internal server error" , "status_code" : 500},
                extra={
                    "status": "system_error",
                    "timestamp": datetime.utcnow().isoformat()
                }
            )],
            timestamp=datetime.utcnow()
        )
        return JSONResponse(
            status_code=200,  # Always return 200 for search
            content=error_response.dict()
        )
    else:
        # For other endpoints, return normal error
        return JSONResponse(
            status_code=500,
            content={
                "headers": {"sender": settings.SERVICE_NAME},
                "body": {"error": "Internal server error"},
                "extra": {
                    "status": "system_error",
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
        )

@app.get("/")
async def root():
    return {
        "message": f"Welcome to {settings.SERVICE_NAME}",
        "version": settings.VERSION,
        "status": "running",
        "docs": "/docs",
        "health": "/health",
        "endpoints": {
            "search" : f"{prefix_value}/search",
            "direct-phone-parsing" : f"{prefix_value}/phones/parse"
            }
        
    }
    
@app.get("/health")
async def health_check():
    from datetime import datetime
    return {
        "status": "healthy", 
        "service": settings.SERVICE_NAME,
        "timestamp": int(datetime.now().timestamp())
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )