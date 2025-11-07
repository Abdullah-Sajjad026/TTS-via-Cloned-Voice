"""
Tests for Audio Processing Utilities
"""
import pytest
import numpy as np
import soundfile as sf
from pathlib import Path
from app.utils.audio import AudioProcessor


class TestAudioProcessor:
    """Test suite for audio processing utilities."""

    @pytest.fixture
    def audio_processor(self):
        """Create AudioProcessor instance."""
        return AudioProcessor(target_sr=22050, min_duration=3.0, max_duration=30.0)

    @pytest.fixture
    def sample_audio_file(self, tmp_path):
        """Create a sample audio file for testing."""
        duration = 5.0  # seconds
        sample_rate = 22050
        samples = int(duration * sample_rate)

        # Generate simple sine wave
        frequency = 440  # A4 note
        t = np.linspace(0, duration, samples)
        audio_data = np.sin(2 * np.pi * frequency * t)

        audio_path = tmp_path / "test_audio.wav"
        sf.write(str(audio_path), audio_data, sample_rate)

        return audio_path

    def test_audio_validation_valid(self, audio_processor, sample_audio_file):
        """Test validation passes for valid audio."""
        is_valid, error = audio_processor.validate_audio(sample_audio_file)
        assert is_valid
        assert error is None

    def test_audio_validation_nonexistent(self, audio_processor):
        """Test validation fails for nonexistent file."""
        is_valid, error = audio_processor.validate_audio(Path("nonexistent.wav"))
        assert not is_valid
        assert "does not exist" in error

    def test_audio_validation_too_short(self, audio_processor, tmp_path):
        """Test validation fails for too-short audio."""
        # Create 1-second audio (below 3s minimum)
        duration = 1.0
        sample_rate = 22050
        samples = int(duration * sample_rate)
        audio_data = np.sin(2 * np.pi * 440 * np.linspace(0, duration, samples))

        audio_path = tmp_path / "short_audio.wav"
        sf.write(str(audio_path), audio_data, sample_rate)

        is_valid, error = audio_processor.validate_audio(audio_path)
        assert not is_valid
        assert "too short" in error.lower()

    def test_get_audio_info(self, audio_processor, sample_audio_file):
        """Test getting audio information."""
        info = audio_processor.get_audio_info(sample_audio_file)

        assert isinstance(info, dict)
        assert "duration" in info
        assert "sample_rate" in info
        assert info["duration"] == pytest.approx(5.0, rel=0.1)

    def test_audio_preprocessing(self, audio_processor, sample_audio_file, tmp_path):
        """Test audio preprocessing."""
        output_path = tmp_path / "processed_audio.wav"

        result = audio_processor.preprocess_audio(
            sample_audio_file,
            output_path,
            normalize=True
        )

        assert result == output_path
        assert output_path.exists()

    def test_quality_score_estimation(self, audio_processor, sample_audio_file):
        """Test audio quality score estimation."""
        score = audio_processor.estimate_quality_score(sample_audio_file)

        assert isinstance(score, float)
        assert 0.0 <= score <= 1.0
