"""
TTS API Routes
Endpoints for voice cloning and speech generation.
"""
import uuid
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from loguru import logger

from app.models.xtts_model import get_model_instance
from app.utils.audio import AudioProcessor
from app.config import settings


router = APIRouter(prefix="/api/v1/tts", tags=["TTS"])
audio_processor = AudioProcessor(
    target_sr=22050,
    min_duration=settings.MIN_REFERENCE_AUDIO_SECONDS,
    max_duration=settings.MAX_REFERENCE_AUDIO_SECONDS
)


def cleanup_file(file_path: Path):
    """Background task to cleanup temporary files."""
    try:
        if file_path.exists():
            file_path.unlink()
            logger.debug(f"Cleaned up: {file_path}")
    except Exception as e:
        logger.error(f"Failed to cleanup {file_path}: {e}")


@router.post("/generate", response_class=FileResponse)
async def generate_speech(
    background_tasks: BackgroundTasks,
    text: str = Form(..., description="Text to synthesize"),
    reference_audio: UploadFile = File(..., description="Reference audio file"),
    language: str = Form("en", description="Language code"),
    speed: float = Form(1.0, ge=0.5, le=2.0, description="Speech speed (0.5-2.0)")
):
    """
    Generate cloned speech from text and reference audio.

    Args:
        text: Text to synthesize (required)
        reference_audio: Reference audio file for voice cloning (required)
        language: Language code (default: en)
        speed: Speech speed multiplier (default: 1.0, range: 0.5-2.0)

    Returns:
        Generated audio file (WAV format)
    """
    logger.info(f"📥 TTS request received: '{text[:50]}...' [{language}]")

    # Validate inputs
    if not text or len(text.strip()) == 0:
        raise HTTPException(status_code=400, detail="Text cannot be empty")

    if len(text) > 5000:
        raise HTTPException(status_code=400, detail="Text too long (max 5000 characters)")

    # Check language support
    model = get_model_instance(
        model_name=settings.MODEL_NAME,
        use_gpu=settings.USE_GPU,
        cache_dir=settings.MODEL_CACHE_DIR
    )

    if language not in model.get_supported_languages():
        raise HTTPException(
            status_code=400,
            detail=f"Language '{language}' not supported. Supported: {model.get_supported_languages()}"
        )

    # Generate unique file names
    request_id = str(uuid.uuid4())
    reference_path = settings.UPLOAD_DIR / f"ref_{request_id}.wav"
    output_path = settings.OUTPUT_DIR / f"output_{request_id}.wav"

    try:
        # Save uploaded reference audio
        logger.info(f"Saving reference audio: {reference_audio.filename}")
        content = await reference_audio.read()
        reference_path.write_bytes(content)

        # Validate audio file
        is_valid, error_msg = audio_processor.validate_audio(reference_path)
        if not is_valid:
            raise HTTPException(status_code=400, detail=f"Invalid reference audio: {error_msg}")

        # Get audio info for logging
        audio_info = audio_processor.get_audio_info(reference_path)
        logger.info(f"Reference audio info: {audio_info}")

        # Preprocess audio if needed
        if reference_path.suffix.lower() != '.wav':
            logger.info("Converting reference audio to WAV")
            reference_path = audio_processor.convert_to_wav(
                reference_path,
                settings.UPLOAD_DIR / f"ref_{request_id}_converted.wav"
            )

        # Generate speech
        logger.info("🎙️ Starting speech generation...")
        result_path = model.generate_speech(
            text=text,
            reference_audio_path=reference_path,
            language=language,
            output_path=output_path,
            speed=speed
        )

        if result_path is None:
            raise HTTPException(status_code=500, detail="Speech generation failed")

        # Schedule cleanup of temporary files
        background_tasks.add_task(cleanup_file, reference_path)
        background_tasks.add_task(cleanup_file, output_path)

        logger.info(f"✅ TTS request completed successfully: {request_id}")

        # Return audio file
        return FileResponse(
            path=str(result_path),
            media_type="audio/wav",
            filename=f"cloned_speech_{request_id}.wav"
        )

    except HTTPException:
        # Re-raise HTTP exceptions
        cleanup_file(reference_path)
        cleanup_file(output_path)
        raise

    except Exception as e:
        logger.error(f"❌ TTS generation failed: {e}")
        cleanup_file(reference_path)
        cleanup_file(output_path)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/languages")
async def get_supported_languages():
    """
    Get list of supported languages.

    Returns:
        List of supported language codes
    """
    model = get_model_instance(
        model_name=settings.MODEL_NAME,
        use_gpu=settings.USE_GPU,
        cache_dir=settings.MODEL_CACHE_DIR
    )

    return {
        "languages": model.get_supported_languages(),
        "count": len(model.get_supported_languages())
    }


@router.get("/model-status")
async def get_model_status():
    """
    Get current model status and configuration.

    Returns:
        Model status information
    """
    model = get_model_instance(
        model_name=settings.MODEL_NAME,
        use_gpu=settings.USE_GPU,
        cache_dir=settings.MODEL_CACHE_DIR
    )

    return model.get_model_status()


@router.post("/validate-audio")
async def validate_audio(audio: UploadFile = File(...)):
    """
    Validate reference audio without generating speech.
    Useful for pre-upload validation.

    Args:
        audio: Audio file to validate

    Returns:
        Validation result with audio info
    """
    temp_path = settings.UPLOAD_DIR / f"validate_{uuid.uuid4()}.wav"

    try:
        # Save temporary file
        content = await audio.read()
        temp_path.write_bytes(content)

        # Validate
        is_valid, error_msg = audio_processor.validate_audio(temp_path)

        if not is_valid:
            return {
                "valid": False,
                "error": error_msg
            }

        # Get audio info
        audio_info = audio_processor.get_audio_info(temp_path)
        quality_score = audio_processor.estimate_quality_score(temp_path)

        return {
            "valid": True,
            "info": audio_info,
            "quality_score": quality_score,
            "recommendations": _get_audio_recommendations(audio_info, quality_score)
        }

    except Exception as e:
        logger.error(f"Audio validation failed: {e}")
        raise HTTPException(status_code=400, detail=f"Validation failed: {str(e)}")

    finally:
        cleanup_file(temp_path)


def _get_audio_recommendations(audio_info: dict, quality_score: float) -> list:
    """Generate recommendations based on audio analysis."""
    recommendations = []

    if audio_info.get("duration", 0) < 6:
        recommendations.append("Audio is shorter than recommended (6-10s for best results)")

    if quality_score < 0.5:
        recommendations.append("Audio quality is low. Use cleaner recording for better results")

    if audio_info.get("sample_rate", 0) < 16000:
        recommendations.append("Low sample rate detected. Higher quality audio recommended")

    if not recommendations:
        recommendations.append("Audio quality looks good!")

    return recommendations
