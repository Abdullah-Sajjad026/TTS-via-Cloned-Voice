# TTS via Cloned Voice - Voice Cloning Web App MVP

A high-quality voice cloning web application using XTTS-v2 for zero-shot text-to-speech with voice cloning capabilities.

## Features

- 🎤 **Zero-shot voice cloning** from 6-10 seconds of reference audio
- 🌍 **17+ languages supported** (EN, ES, FR, DE, IT, PT, PL, TR, RU, NL, CS, AR, ZH-CN, JA, HU, KO, HI)
- ⚡ **High-quality synthesis** using XTTS-v2 (Coqui TTS)
- 🍎 **Apple Silicon optimized** with MPS (Metal Performance Shaders) support
- 🎯 **Production-ready** backend with comprehensive error handling

## Tech Stack

### Backend
- **Python 3.9+** with FastAPI
- **XTTS-v2** (Coqui TTS) for voice cloning
- **PyTorch** with MPS support for M1/M2/M3 Macs
- **Librosa** for audio preprocessing

### Frontend (Minimal MVP)
- **Vanilla HTML/CSS/JavaScript** with modern UI
- **Native Fetch API** for API communication
- **Ready to upgrade** to React/Next.js

## System Requirements

### Development (MacBook M2 Air - Optimized)
- macOS 12.0+
- 16GB+ RAM (24GB recommended)
- Python 3.9-3.11
- ~5GB free disk space
- No Node.js required for basic setup

### Performance Expectations (M2 Mac)
- Model load: 30-60 seconds (first time)
- Inference: 5-10 seconds per sentence
- Memory usage: 4-6GB during inference

## Quick Start

### Backend Setup (15-20 minutes first time)

```bash
cd backend

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux

# Install dependencies (takes 5-10 minutes)
pip install --upgrade pip
pip install -r requirements.txt

# Run the server
python app/main.py
```

Server will run on `http://localhost:8000`

**First startup**: Takes 30-60 seconds to download and load XTTS-v2 model (~2GB)

### Frontend Setup (1 minute)

```bash
# In a new terminal (keep backend running)
cd frontend

# Start simple web server
python3 -m http.server 3000

# Or just open index.html directly in your browser
open index.html  # macOS
```

App will run on `http://localhost:3000`

### Test It!

1. Open http://localhost:3000 in your browser
2. Upload a 6-10 second audio file of a voice
3. Enter text to synthesize
4. Click "Generate Cloned Speech"
5. Wait 5-15 seconds and listen to the result!

**For detailed setup instructions**, see [SETUP.md](SETUP.md)

## API Documentation

### POST /api/v1/tts/generate

Generate cloned speech from text and reference audio.

**Request:**
- `text` (string): Text to synthesize
- `reference_audio` (file): Reference audio file (WAV/MP3, 6-10s)
- `language` (string): Language code (default: "en")

**Response:**
- Audio file (WAV format)

### GET /api/v1/health

Check API health and model status.

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration
│   │   ├── models/
│   │   │   └── xtts_model.py    # XTTS-v2 wrapper
│   │   ├── routes/
│   │   │   └── tts_routes.py    # API endpoints
│   │   └── utils/
│   │       ├── audio.py         # Audio processing
│   │       └── device.py        # Device detection
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   └── src/
└── README.md
```

## Development Notes

### XTTS-v2 Model Details
- Zero-shot cloning from short audio samples
- Supports streaming inference
- Captures prosody, emotion, pitch, and timbre
- GPU acceleration via MPS on Apple Silicon

### Audio Quality Tips
- Use clean reference audio (low background noise)
- 16-48kHz sample rate recommended
- Mono audio preferred
- 6-10 seconds optimal length

## Roadmap

### Completed ✅
- [x] Core XTTS-v2 integration with MPS support
- [x] Audio preprocessing and validation pipeline
- [x] RESTful API with FastAPI
- [x] Comprehensive error handling and logging
- [x] Device detection (CUDA/MPS/CPU)
- [x] Speed control (0.5x - 2.0x)
- [x] Minimal test frontend
- [x] Complete test suite

### Upcoming 🚀
- [ ] Voice embedding caching for faster repeated generation
- [ ] Batch processing multiple texts
- [ ] Advanced audio controls (pitch adjustment, emotion control)
- [ ] React/Next.js production frontend
- [ ] User authentication and API keys
- [ ] Cloud deployment (Modal/Render)
- [ ] Voice library with pre-selected voices
- [ ] Real-time streaming support

## License

MIT

## Acknowledgments

Built with [XTTS-v2](https://github.com/coqui-ai/TTS) by Coqui AI
