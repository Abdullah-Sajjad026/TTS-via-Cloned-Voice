# Voice Cloning TTS - Frontend

Minimal test interface for the Voice Cloning TTS API.

## Quick Start

### Option 1: Simple HTML Interface (Recommended for Testing)

1. Make sure the backend is running on `http://localhost:8000`

2. Open `index.html` in your browser:
   ```bash
   # macOS
   open index.html

   # Or use a local server (recommended)
   python3 -m http.server 3000
   # Then visit: http://localhost:3000
   ```

3. Upload a reference audio file and enter text to generate cloned speech

### Option 2: React App (Coming Soon)

A full React frontend will be added for production use.

## Features

- 🎤 Audio file upload with validation
- 📝 Text input for synthesis
- 🌍 Language selection (17+ languages)
- ⚡ Speed control (0.5x - 2.0x)
- 🔊 Audio playback and download
- ✅ Real-time audio validation
- 📊 API health monitoring

## Usage

1. **Upload Reference Audio**: Select a 6-10 second audio clip of the voice you want to clone
2. **Enter Text**: Type or paste the text you want to synthesize
3. **Select Language**: Choose the target language
4. **Adjust Speed**: (Optional) Change speech speed
5. **Validate** (Optional): Test if your audio is suitable for cloning
6. **Generate**: Click "Generate Cloned Speech" and wait 5-15 seconds
7. **Listen & Download**: Play the result and download if satisfied

## Requirements

- Modern web browser (Chrome, Firefox, Safari, Edge)
- Backend API running on `http://localhost:8000`

## Configuration

To change the API endpoint, edit the `API_BASE_URL` constant in `index.html`:

```javascript
const API_BASE_URL = 'http://localhost:8000';
```

## Troubleshooting

### Cannot Connect to API
- Make sure backend is running: `cd backend && python app/main.py`
- Check backend is accessible at `http://localhost:8000/health`
- Check browser console for CORS errors

### Audio Validation Fails
- Ensure audio is 3-30 seconds long
- Use clean audio with minimal background noise
- Supported formats: WAV, MP3, FLAC, OGG

### Generation Takes Too Long
- Expected: 5-15 seconds on M2 Mac
- If longer, check backend logs for issues
- Ensure model is loaded (check `/health` endpoint)

## Future Enhancements

- [ ] React/Next.js frontend
- [ ] Voice library (pre-selected voices)
- [ ] Batch processing
- [ ] Advanced audio controls
- [ ] User authentication
- [ ] Usage analytics
