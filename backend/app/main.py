"""
FastAPI Application Entry Point
Voice Cloning TTS Service with XTTS-v2
"""
import sys
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from app.config import settings
from app.routes import tts_routes
from app.models.xtts_model import get_model_instance
from app.utils.device import get_device_info


# Configure logging
logger.remove()  # Remove default handler
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level="INFO" if not settings.DEBUG else "DEBUG"
)
logger.add(
    "logs/app_{time:YYYY-MM-DD}.log",
    rotation="00:00",
    retention="7 days",
    level="DEBUG"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("=" * 60)
    logger.info("🚀 Starting Voice Cloning TTS Service")
    logger.info("=" * 60)

    # Log configuration
    logger.info(f"Environment: {'Development' if settings.DEBUG else 'Production'}")
    logger.info(f"Model: {settings.MODEL_NAME}")
    logger.info(f"GPU Enabled: {settings.USE_GPU}")

    # Log device information
    device_info = get_device_info()
    logger.info(f"Device Info: {device_info}")

    # Initialize and load model
    try:
        logger.info("Loading XTTS-v2 model...")
        model = get_model_instance(
            model_name=settings.MODEL_NAME,
            use_gpu=settings.USE_GPU,
            cache_dir=settings.MODEL_CACHE_DIR
        )

        success = model.load_model()
        if success:
            logger.info("✅ Model loaded successfully")
            logger.info(f"Supported languages: {len(model.get_supported_languages())}")
        else:
            logger.error("❌ Model loading failed")
            logger.warning("Service will start but TTS endpoints may not work")

    except Exception as e:
        logger.error(f"❌ Failed to initialize model: {e}")
        logger.warning("Service will start but TTS endpoints may not work")

    logger.info("=" * 60)
    logger.info(f"🌐 Server ready at http://{settings.HOST}:{settings.PORT}")
    logger.info(f"📚 API docs at http://{settings.HOST}:{settings.PORT}/docs")
    logger.info("=" * 60)

    yield

    # Shutdown
    logger.info("=" * 60)
    logger.info("🛑 Shutting down Voice Cloning TTS Service")
    logger.info("=" * 60)

    try:
        model = get_model_instance()
        model.unload_model()
        logger.info("✅ Model unloaded")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")


# Create FastAPI application
app = FastAPI(
    title="Voice Cloning TTS API",
    description="High-quality voice cloning and text-to-speech using XTTS-v2",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc) if settings.DEBUG else "An error occurred"
        }
    )


# Include routers
app.include_router(tts_routes.router)


# Health check endpoint
@app.get("/health", tags=["System"])
async def health_check():
    """
    Health check endpoint.
    Returns service status and model information.
    """
    try:
        model = get_model_instance()
        model_status = model.get_model_status()

        return {
            "status": "healthy",
            "service": "Voice Cloning TTS",
            "version": "1.0.0",
            "model": model_status,
            "device_info": get_device_info()
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }


@app.get("/", tags=["System"])
async def root():
    """Root endpoint with service information."""
    return {
        "service": "Voice Cloning TTS API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "endpoints": {
            "generate_speech": "POST /api/v1/tts/generate",
            "get_languages": "GET /api/v1/tts/languages",
            "model_status": "GET /api/v1/tts/model-status",
            "validate_audio": "POST /api/v1/tts/validate-audio"
        }
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )
