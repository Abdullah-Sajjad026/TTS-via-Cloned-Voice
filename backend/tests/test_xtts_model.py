"""
Tests for XTTS-v2 Model Wrapper
"""
import pytest
from pathlib import Path
from app.models.xtts_model import XTTSModel, get_model_instance
from app.utils.device import get_optimal_device


class TestXTTSModel:
    """Test suite for XTTS-v2 model wrapper."""

    def test_model_initialization(self):
        """Test model can be initialized."""
        model = XTTSModel(use_gpu=True)
        assert model is not None
        assert model.model_name == "tts_models/multilingual/multi-dataset/xtts_v2"
        assert not model.is_loaded

    def test_device_detection(self):
        """Test device detection works correctly."""
        device, device_type = get_optimal_device(use_gpu=True)
        assert device is not None
        assert device_type in ["cuda", "mps", "cpu"]

    def test_supported_languages(self):
        """Test that model reports supported languages."""
        model = XTTSModel()
        languages = model.get_supported_languages()
        assert isinstance(languages, list)
        assert len(languages) > 0
        assert "en" in languages
        assert "es" in languages

    def test_model_status(self):
        """Test model status reporting."""
        model = XTTSModel()
        status = model.get_model_status()
        assert isinstance(status, dict)
        assert "is_loaded" in status
        assert "device" in status
        assert "supported_languages" in status

    def test_singleton_pattern(self):
        """Test that get_model_instance returns same instance."""
        model1 = get_model_instance()
        model2 = get_model_instance()
        assert model1 is model2


@pytest.mark.slow
class TestXTTSModelIntegration:
    """Integration tests that require model loading."""

    @pytest.fixture(scope="class")
    def loaded_model(self):
        """Fixture that loads the model once for all tests."""
        model = get_model_instance(use_gpu=True)
        success = model.load_model()
        assert success, "Failed to load model"
        yield model
        model.unload_model()

    def test_model_loading(self, loaded_model):
        """Test model can be loaded successfully."""
        assert loaded_model.is_loaded
        assert loaded_model.model is not None

    @pytest.mark.skipif(
        not Path("tests/fixtures/sample_audio.wav").exists(),
        reason="Test audio file not found"
    )
    def test_speech_generation(self, loaded_model, tmp_path):
        """Test speech generation with sample audio."""
        test_text = "Hello, this is a test of the voice cloning system."
        reference_audio = Path("tests/fixtures/sample_audio.wav")
        output_path = tmp_path / "output.wav"

        result = loaded_model.generate_speech(
            text=test_text,
            reference_audio_path=reference_audio,
            language="en",
            output_path=output_path
        )

        assert result is not None
        assert output_path.exists()
        assert output_path.stat().st_size > 0
