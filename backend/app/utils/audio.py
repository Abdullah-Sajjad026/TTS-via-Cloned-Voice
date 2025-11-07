"""
Audio processing utilities for voice cloning.
Handles validation, preprocessing, and format conversion.
"""
import librosa
import soundfile as sf
import numpy as np
from pathlib import Path
from typing import Tuple, Optional
from loguru import logger
from pydub import AudioSegment


class AudioProcessor:
    """Handles audio file processing and validation."""

    def __init__(
        self,
        target_sr: int = 22050,
        min_duration: float = 3.0,
        max_duration: float = 30.0
    ):
        """
        Initialize audio processor.

        Args:
            target_sr: Target sample rate for resampling
            min_duration: Minimum audio duration in seconds
            max_duration: Maximum audio duration in seconds
        """
        self.target_sr = target_sr
        self.min_duration = min_duration
        self.max_duration = max_duration

    def validate_audio(self, audio_path: Path) -> Tuple[bool, Optional[str]]:
        """
        Validate audio file for voice cloning.

        Args:
            audio_path: Path to audio file

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not audio_path.exists():
            return False, "Audio file does not exist"

        try:
            # Load audio to check validity
            audio, sr = librosa.load(str(audio_path), sr=None, mono=False)

            # Check duration
            duration = librosa.get_duration(y=audio, sr=sr)
            if duration < self.min_duration:
                return False, f"Audio too short ({duration:.1f}s). Minimum {self.min_duration}s required."
            if duration > self.max_duration:
                return False, f"Audio too long ({duration:.1f}s). Maximum {self.max_duration}s allowed."

            # Check if audio is silent or corrupted
            if np.max(np.abs(audio)) < 0.001:
                return False, "Audio appears to be silent or corrupted"

            logger.info(f"Audio validation passed: {duration:.1f}s @ {sr}Hz")
            return True, None

        except Exception as e:
            logger.error(f"Audio validation failed: {e}")
            return False, f"Failed to process audio: {str(e)}"

    def preprocess_audio(
        self,
        audio_path: Path,
        output_path: Path,
        normalize: bool = True,
        reduce_noise: bool = False
    ) -> Path:
        """
        Preprocess audio for optimal voice cloning.

        Args:
            audio_path: Input audio path
            output_path: Output audio path
            normalize: Whether to normalize audio
            reduce_noise: Whether to apply noise reduction

        Returns:
            Path to preprocessed audio
        """
        logger.info(f"Preprocessing audio: {audio_path}")

        # Load audio
        audio, sr = librosa.load(str(audio_path), sr=self.target_sr, mono=True)

        # Normalize volume
        if normalize:
            audio = self._normalize_audio(audio)

        # Basic noise reduction (trim silence)
        if reduce_noise:
            audio, _ = librosa.effects.trim(audio, top_db=20)

        # Ensure audio isn't too quiet or too loud
        max_amplitude = np.max(np.abs(audio))
        if max_amplitude > 0:
            audio = audio / max_amplitude * 0.95

        # Save processed audio
        sf.write(str(output_path), audio, self.target_sr)
        logger.info(f"Audio preprocessed and saved to: {output_path}")

        return output_path

    def convert_to_wav(self, input_path: Path, output_path: Path) -> Path:
        """
        Convert audio file to WAV format.

        Args:
            input_path: Input audio file
            output_path: Output WAV file path

        Returns:
            Path to converted WAV file
        """
        try:
            audio = AudioSegment.from_file(str(input_path))
            audio = audio.set_channels(1)  # Convert to mono
            audio = audio.set_frame_rate(self.target_sr)
            audio.export(str(output_path), format="wav")
            logger.info(f"Converted {input_path} to WAV format")
            return output_path
        except Exception as e:
            logger.error(f"Failed to convert audio to WAV: {e}")
            raise

    def get_audio_info(self, audio_path: Path) -> dict:
        """
        Get detailed information about audio file.

        Args:
            audio_path: Path to audio file

        Returns:
            Dictionary with audio metadata
        """
        try:
            audio, sr = librosa.load(str(audio_path), sr=None)
            duration = librosa.get_duration(y=audio, sr=sr)

            return {
                "duration": round(duration, 2),
                "sample_rate": sr,
                "channels": 1 if audio.ndim == 1 else audio.shape[0],
                "samples": len(audio),
                "max_amplitude": float(np.max(np.abs(audio))),
                "rms_energy": float(np.sqrt(np.mean(audio**2)))
            }
        except Exception as e:
            logger.error(f"Failed to get audio info: {e}")
            return {}

    @staticmethod
    def _normalize_audio(audio: np.ndarray) -> np.ndarray:
        """
        Normalize audio to [-1, 1] range.

        Args:
            audio: Audio array

        Returns:
            Normalized audio array
        """
        max_val = np.max(np.abs(audio))
        if max_val > 0:
            return audio / max_val
        return audio

    @staticmethod
    def estimate_quality_score(audio_path: Path) -> float:
        """
        Estimate audio quality score (0-1).
        Based on signal-to-noise ratio and other metrics.

        Args:
            audio_path: Path to audio file

        Returns:
            Quality score between 0 and 1
        """
        try:
            audio, sr = librosa.load(str(audio_path), sr=22050)

            # Calculate various quality metrics
            rms = np.sqrt(np.mean(audio**2))
            peak = np.max(np.abs(audio))

            # Simple heuristic: good audio has reasonable RMS and peak values
            quality_score = min(1.0, (rms / 0.1) * (peak / 0.8))

            return round(quality_score, 2)
        except Exception:
            return 0.0
