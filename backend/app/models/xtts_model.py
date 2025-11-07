"""
XTTS-v2 Model Wrapper with MPS Support
Handles model loading, voice cloning, and TTS generation.
"""
import torch
import time
from pathlib import Path
from typing import Optional, Union, List
from loguru import logger
from TTS.api import TTS

from app.utils.device import get_optimal_device, optimize_for_device, DeviceType
from app.utils.audio import AudioProcessor


class XTTSModel:
    """
    Production-ready XTTS-v2 model wrapper.
    Handles voice cloning and text-to-speech generation.
    """

    def __init__(
        self,
        model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2",
        use_gpu: bool = True,
        cache_dir: Optional[Path] = None
    ):
        """
        Initialize XTTS-v2 model.

        Args:
            model_name: TTS model identifier
            use_gpu: Whether to use GPU acceleration
            cache_dir: Directory for model cache
        """
        self.model_name = model_name
        self.use_gpu = use_gpu
        self.cache_dir = cache_dir

        self.model: Optional[TTS] = None
        self.device: Optional[torch.device] = None
        self.device_type: Optional[DeviceType] = None
        self.is_loaded = False

        self.audio_processor = AudioProcessor()

        logger.info(f"Initializing XTTS-v2 Model: {model_name}")

    def load_model(self) -> bool:
        """
        Load the XTTS-v2 model with optimal device settings.

        Returns:
            True if successful, False otherwise
        """
        if self.is_loaded:
            logger.info("Model already loaded")
            return True

        try:
            start_time = time.time()
            logger.info("🔄 Loading XTTS-v2 model (this may take 30-60 seconds)...")

            # Detect optimal device
            self.device, self.device_type = get_optimal_device(self.use_gpu)
            logger.info(f"Using device: {self.device_type.upper()}")

            # Get device-specific optimizations
            optimizations = optimize_for_device(self.device_type)
            logger.info(f"Optimizations: {optimizations}")

            # Load model
            self.model = TTS(
                model_name=self.model_name,
                progress_bar=True,
                gpu=(self.device_type in ["cuda", "mps"])
            )

            # Move model to device (for MPS/CUDA)
            if self.device_type != "cpu":
                try:
                    self.model.to(self.device)
                    logger.info(f"✅ Model moved to {self.device_type.upper()}")
                except Exception as e:
                    logger.warning(f"Failed to move model to {self.device_type}: {e}")
                    logger.info("Falling back to CPU")
                    self.device = torch.device("cpu")
                    self.device_type = "cpu"

            self.is_loaded = True
            load_time = time.time() - start_time

            logger.info(f"✅ Model loaded successfully in {load_time:.1f}s")
            self._log_model_info()

            return True

        except Exception as e:
            logger.error(f"❌ Failed to load model: {e}")
            self.is_loaded = False
            return False

    def generate_speech(
        self,
        text: str,
        reference_audio_path: Union[str, Path],
        language: str = "en",
        output_path: Optional[Union[str, Path]] = None,
        speed: float = 1.0
    ) -> Optional[Path]:
        """
        Generate cloned speech from text and reference audio.

        Args:
            text: Text to synthesize
            reference_audio_path: Path to reference audio for voice cloning
            language: Language code (e.g., 'en', 'es', 'fr')
            output_path: Path to save generated audio (auto-generated if None)
            speed: Speech speed multiplier (0.5-2.0)

        Returns:
            Path to generated audio file, or None if failed
        """
        if not self.is_loaded:
            logger.error("Model not loaded. Call load_model() first.")
            return None

        try:
            reference_audio_path = Path(reference_audio_path)
            if not reference_audio_path.exists():
                logger.error(f"Reference audio not found: {reference_audio_path}")
                return None

            # Validate and preprocess reference audio
            is_valid, error_msg = self.audio_processor.validate_audio(reference_audio_path)
            if not is_valid:
                logger.error(f"Invalid reference audio: {error_msg}")
                return None

            # Auto-generate output path if not provided
            if output_path is None:
                output_path = Path(f"output_{int(time.time())}.wav")
            else:
                output_path = Path(output_path)

            # Ensure output directory exists
            output_path.parent.mkdir(parents=True, exist_ok=True)

            start_time = time.time()
            logger.info(f"🎙️ Generating speech for text: '{text[:50]}...'")
            logger.info(f"   Reference: {reference_audio_path.name}")
            logger.info(f"   Language: {language}")

            # Generate speech
            self.model.tts_to_file(
                text=text,
                speaker_wav=str(reference_audio_path),
                language=language,
                file_path=str(output_path),
                speed=speed
            )

            inference_time = time.time() - start_time
            logger.info(f"✅ Speech generated in {inference_time:.1f}s")
            logger.info(f"   Output: {output_path}")

            # Log audio info
            audio_info = self.audio_processor.get_audio_info(output_path)
            logger.info(f"   Duration: {audio_info.get('duration', 'N/A')}s")

            return output_path

        except Exception as e:
            logger.error(f"❌ Speech generation failed: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return None

    def generate_speech_streaming(
        self,
        text: str,
        reference_audio_path: Union[str, Path],
        language: str = "en"
    ):
        """
        Generate speech with streaming (yields audio chunks).

        Args:
            text: Text to synthesize
            reference_audio_path: Path to reference audio
            language: Language code

        Yields:
            Audio chunks (numpy arrays)
        """
        if not self.is_loaded:
            logger.error("Model not loaded")
            return

        try:
            reference_audio_path = Path(reference_audio_path)

            logger.info("🌊 Starting streaming inference...")

            # XTTS-v2 streaming support
            chunks = self.model.tts_stream(
                text=text,
                speaker_wav=str(reference_audio_path),
                language=language
            )

            for chunk in chunks:
                yield chunk

            logger.info("✅ Streaming completed")

        except Exception as e:
            logger.error(f"❌ Streaming failed: {e}")

    def get_supported_languages(self) -> List[str]:
        """
        Get list of supported language codes.

        Returns:
            List of language codes
        """
        # XTTS-v2 supported languages
        return [
            "en",  # English
            "es",  # Spanish
            "fr",  # French
            "de",  # German
            "it",  # Italian
            "pt",  # Portuguese
            "pl",  # Polish
            "tr",  # Turkish
            "ru",  # Russian
            "nl",  # Dutch
            "cs",  # Czech
            "ar",  # Arabic
            "zh-cn",  # Chinese
            "ja",  # Japanese
            "hu",  # Hungarian
            "ko",  # Korean
            "hi"   # Hindi
        ]

    def unload_model(self):
        """Unload model from memory."""
        if self.model is not None:
            del self.model
            self.model = None
            self.is_loaded = False

            # Clear GPU cache if available
            if self.device_type == "cuda" and torch.cuda.is_available():
                torch.cuda.empty_cache()
            elif self.device_type == "mps" and torch.backends.mps.is_available():
                torch.mps.empty_cache()

            logger.info("Model unloaded from memory")

    def _log_model_info(self):
        """Log model configuration and capabilities."""
        info = {
            "model": self.model_name,
            "device": self.device_type,
            "gpu_enabled": self.use_gpu,
            "supported_languages": len(self.get_supported_languages()),
            "streaming_supported": True
        }
        logger.info(f"Model Info: {info}")

    def get_model_status(self) -> dict:
        """
        Get current model status and configuration.

        Returns:
            Dictionary with model status
        """
        return {
            "is_loaded": self.is_loaded,
            "model_name": self.model_name,
            "device": self.device_type,
            "gpu_enabled": self.use_gpu,
            "supported_languages": self.get_supported_languages()
        }


# Global model instance (singleton pattern)
_model_instance: Optional[XTTSModel] = None


def get_model_instance(
    model_name: str = "tts_models/multilingual/multi-dataset/xtts_v2",
    use_gpu: bool = True,
    cache_dir: Optional[Path] = None
) -> XTTSModel:
    """
    Get or create global model instance (singleton).

    Args:
        model_name: TTS model identifier
        use_gpu: Whether to use GPU
        cache_dir: Model cache directory

    Returns:
        XTTSModel instance
    """
    global _model_instance

    if _model_instance is None:
        _model_instance = XTTSModel(
            model_name=model_name,
            use_gpu=use_gpu,
            cache_dir=cache_dir
        )

    return _model_instance
