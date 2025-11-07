# Voice Cloning TTS Backend

High-quality voice cloning and text-to-speech backend using XTTS-v2, optimized for Apple Silicon (M1/M2/M3).

## Features

- 🎤 **XTTS-v2 Integration**: Zero-shot voice cloning from 6-10 seconds of reference audio
- 🍎 **Apple Silicon Optimized**: MPS (Metal Performance Shaders) acceleration for M1/M2/M3 Macs
- 🌍 **17+ Languages**: Multilingual support (EN, ES, FR, DE, IT, PT, PL, TR, RU, NL, CS, AR, ZH-CN, JA, HU, KO, HI)
- ⚡ **Production Ready**: Comprehensive error handling, logging, and audio validation
- 🔧 **RESTful API**: FastAPI-based with automatic documentation

## System Requirements

- **macOS 12.0+** (for MPS support on Apple Silicon)
- **Python 3.9-3.11** (avoid 3.12 due to dependency issues)
- **16GB+ RAM** (24GB recommended)
- **~5GB free disk space** (for model cache)

## Quick Start

### 1. Setup Virtual Environment

```bash
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
```

### 2. Install Dependencies

```bash
# Install requirements
pip install --upgrade pip
pip install -r requirements.txt
```

**Note**: First installation may take 5-10 minutes as it downloads the XTTS-v2 model (~2GB).

### 3. Configuration

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Edit `.env` if needed (defaults are optimized for M2 Mac):

```env
HOST=0.0.0.0
PORT=8000
DEBUG=true
USE_GPU=true
```

### 4. Run the Server

```bash
# Method 1: Direct Python
python app/main.py

# Method 2: Using Uvicorn (for development)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Server will start at: `http://localhost:8000`

**First startup**: Takes 30-60 seconds to load the model. Watch the logs for progress.

### 5. Test the API

Visit `http://localhost:8000/docs` for interactive API documentation.

Or test with curl:

```bash
# Health check
curl http://localhost:8000/health

# Get supported languages
curl http://localhost:8000/api/v1/tts/languages

# Generate speech (requires reference audio file)
curl -X POST "http://localhost:8000/api/v1/tts/generate" \
  -F "text=Hello, this is a test of voice cloning" \
  -F "reference_audio=@/path/to/your/audio.wav" \
  -F "language=en" \
  --output cloned_speech.wav
```

## API Endpoints

### POST `/api/v1/tts/generate`
Generate cloned speech from text and reference audio.

**Parameters**:
- `text` (string): Text to synthesize
- `reference_audio` (file): Reference audio (WAV/MP3, 6-10s recommended)
- `language` (string): Language code (default: "en")
- `speed` (float): Speech speed multiplier (0.5-2.0, default: 1.0)

**Response**: Audio file (WAV format)

### GET `/api/v1/tts/languages`
Get list of supported languages.

### GET `/api/v1/tts/model-status`
Get current model status and configuration.

### POST `/api/v1/tts/validate-audio`
Validate reference audio without generating speech.

### GET `/health`
Health check endpoint with system information.

## Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration management
│   ├── models/
│   │   └── xtts_model.py    # XTTS-v2 wrapper
│   ├── routes/
│   │   └── tts_routes.py    # API endpoints
│   └── utils/
│       ├── audio.py         # Audio processing
│       └── device.py        # Device detection (MPS/CUDA/CPU)
├── tests/                   # Test suite
├── uploads/                 # Temporary upload directory
├── outputs/                 # Generated audio output
├── logs/                    # Application logs
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Performance Expectations (M2 Mac)

| Operation | Time |
|-----------|------|
| Model Load (first time) | 30-60s |
| Speech Generation (1 sentence) | 5-10s |
| Memory Usage | 4-6GB |

## Audio Quality Guidelines

For best voice cloning results:

1. **Reference Audio**:
   - Duration: 6-10 seconds (minimum 3s, maximum 30s)
   - Format: WAV, MP3, FLAC, or OGG
   - Quality: Clean recording with minimal background noise
   - Sample Rate: 16kHz or higher
   - Channels: Mono preferred

2. **Input Text**:
   - Maximum: 5000 characters
   - Use proper punctuation for natural prosody

## Testing

Run the test suite:

```bash
# Run all tests (excluding slow tests)
pytest

# Run all tests including slow ones (model loading tests)
pytest -m slow

# Run specific test file
pytest tests/test_audio.py

# Run with coverage
pytest --cov=app tests/
```

## Troubleshooting

### Model Loading Issues

**Problem**: Model fails to load or takes too long
```
Solution:
- Check internet connection (first download requires internet)
- Ensure 5GB+ free disk space
- Try clearing model cache: rm -rf ./.models/
```

### MPS Device Not Available

**Problem**: Falls back to CPU despite having Apple Silicon
```
Solution:
- Ensure macOS 12.0+
- Update PyTorch: pip install --upgrade torch
- Check: python -c "import torch; print(torch.backends.mps.is_available())"
```

### Audio Processing Errors

**Problem**: "Invalid reference audio" errors
```
Solution:
- Test audio with validation endpoint first: /api/v1/tts/validate-audio
- Ensure audio is 6-10 seconds long
- Convert to WAV if using other formats
- Check audio isn't silent or corrupted
```

### Out of Memory

**Problem**: Process killed or OOM errors
```
Solution:
- Close other applications
- Reduce concurrent requests
- Consider cloud GPU for production (Modal, Render)
```

## Development

### Adding New Features

1. Create feature branch
2. Add tests in `tests/`
3. Update API documentation
4. Test with `pytest`
5. Submit PR

### Code Style

```bash
# Format code (optional)
pip install black isort
black app/ tests/
isort app/ tests/
```

## Production Deployment

For production, consider:

1. **Cloud GPU**: Modal, Render, or AWS for faster inference
2. **Load Balancing**: Multiple instances for concurrent requests
3. **Caching**: Cache voice embeddings for repeated voices
4. **Rate Limiting**: Prevent abuse
5. **Authentication**: Add API keys or JWT
6. **Monitoring**: Add Prometheus/Grafana

Example Modal deployment coming soon...

## Resources

- [XTTS-v2 Documentation](https://github.com/coqui-ai/TTS)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [PyTorch MPS Backend](https://pytorch.org/docs/stable/notes/mps.html)

## License

MIT License - See LICENSE file for details

## Support

For issues or questions:
1. Check `/health` endpoint for system status
2. Review logs in `logs/` directory
3. Open an issue on GitHub
