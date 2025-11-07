# Setup Guide - Voice Cloning TTS App

Complete step-by-step setup guide for your M2 MacBook Air.

## Prerequisites Check

Before starting, verify you have:

```bash
# Check Python version (should be 3.9-3.11)
python3 --version

# Check available disk space (need ~5GB)
df -h

# Check RAM (you have 24GB, perfect!)
system_profiler SPHardwareDataType | grep "Memory:"
```

## Step 1: Backend Setup (15-20 minutes)

### 1.1 Navigate to Backend Directory

```bash
cd backend
```

### 1.2 Create Virtual Environment

```bash
# Create venv
python3 -m venv venv

# Activate it
source venv/bin/activate

# Your prompt should now show (venv)
```

### 1.3 Upgrade pip

```bash
pip install --upgrade pip
```

### 1.4 Install Dependencies

**Important**: This will take 5-10 minutes as it downloads PyTorch, TTS models, and other dependencies.

```bash
pip install -r requirements.txt
```

**Expected output**:
- PyTorch installation (~1-2 minutes)
- TTS library installation (~2-3 minutes)
- Other dependencies (~1 minute)
- Total download: ~1-2GB

### 1.5 Create Environment File

```bash
cp .env.example .env
```

The defaults are already optimized for your M2 Mac, but you can edit if needed:

```bash
nano .env  # or use your preferred editor
```

### 1.6 Test Backend

```bash
# Run the server
python app/main.py
```

**What to expect**:

1. **First startup** (30-60 seconds):
   ```
   Loading XTTS-v2 model (this may take 30-60 seconds)...
   Downloading model files... [Progress bar]
   Apple Silicon MPS GPU detected and functional
   Model loaded successfully in 45.2s
   Server ready at http://0.0.0.0:8000
   ```

2. **Subsequent startups** (5-10 seconds):
   ```
   Loading XTTS-v2 model...
   Model loaded successfully in 7.3s
   Server ready at http://0.0.0.0:8000
   ```

3. Open your browser and visit: `http://localhost:8000/docs`
   - You should see the interactive API documentation

4. Test health endpoint:
   ```bash
   # In a new terminal
   curl http://localhost:8000/health
   ```

   Expected response:
   ```json
   {
     "status": "healthy",
     "service": "Voice Cloning TTS",
     "model": {
       "is_loaded": true,
       "device": "mps"
     }
   }
   ```

## Step 2: Frontend Setup (2 minutes)

### 2.1 Navigate to Frontend

```bash
# In a new terminal (keep backend running)
cd frontend
```

### 2.2 Start Simple HTTP Server

```bash
# Python 3 comes with a built-in web server
python3 -m http.server 3000
```

### 2.3 Open in Browser

```bash
# macOS
open http://localhost:3000

# Or manually visit: http://localhost:3000
```

## Step 3: Test Voice Cloning

### 3.1 Prepare Test Audio

You need a 6-10 second audio clip. Options:

**Option A: Record your own**
1. Use QuickTime Player (comes with macOS)
2. File > New Audio Recording
3. Record yourself speaking for ~8 seconds
4. Save as `test_voice.wav`

**Option B: Use sample audio**
Download a sample from any source or use speech from a video.

### 3.2 Generate Cloned Speech

1. In the web interface (http://localhost:3000):
   - Upload your test audio
   - Enter some text (e.g., "Hello! This is a test of the voice cloning system.")
   - Click "Validate Audio" (optional but recommended)
   - Click "Generate Cloned Speech"

2. Wait 5-15 seconds (watch the backend terminal for progress)

3. Listen to the result!

### 3.3 Verify in Backend Logs

Your backend terminal should show:
```
📥 TTS request received: 'Hello! This is a test...' [en]
Saving reference audio: test_voice.wav
Reference audio info: {'duration': 8.2, 'sample_rate': 22050}
🎙️ Starting speech generation...
✅ Speech generated in 8.3s
   Output: outputs/output_xxx.wav
   Duration: 5.1s
✅ TTS request completed successfully
```

## Troubleshooting

### Issue: "Model loading failed"

**Cause**: Usually network/download issues

**Solution**:
```bash
# Clear model cache and retry
rm -rf backend/.models/
python backend/app/main.py
```

### Issue: "MPS not available"

**Cause**: PyTorch MPS not properly installed

**Solution**:
```bash
# Reinstall PyTorch
pip install --upgrade --force-reinstall torch torchvision torchaudio
```

### Issue: "Cannot connect to API"

**Cause**: Backend not running or port conflict

**Solution**:
```bash
# Check if backend is running
lsof -i :8000

# If something else is using port 8000, change it:
# Edit backend/.env and set PORT=8001
```

### Issue: "Audio validation failed - too short"

**Cause**: Reference audio is less than 3 seconds

**Solution**:
- Record longer audio (6-10 seconds recommended)
- Or edit `backend/.env` to lower minimum:
  ```
  MIN_REFERENCE_AUDIO_SECONDS=2
  ```

### Issue: Generation is very slow (>60 seconds)

**Possible causes**:
1. Not using MPS (check health endpoint - should show "device": "mps")
2. System under heavy load (close other apps)
3. Long text (try shorter sentences first)

**Solution**:
```bash
# Check device being used
curl http://localhost:8000/api/v1/tts/model-status

# Should show: "device": "mps"
# If shows "cpu", check logs for MPS errors
```

## Performance Benchmarks (Your M2 Mac)

Expected performance on M2 Air with 24GB RAM:

| Operation | First Time | Subsequent |
|-----------|-----------|------------|
| Model Load | 30-60s | 5-10s |
| Generate (1 sentence) | 8-15s | 5-10s |
| Generate (paragraph) | 15-30s | 10-20s |
| Validate Audio | <1s | <1s |
| Memory Usage | 4-6GB | 4-6GB |

## Next Steps

### Recommended First Tasks

1. **Test with different voices**
   - Try various reference audios
   - Compare quality with different audio lengths

2. **Test multilingual**
   - Try Spanish, French, or other languages
   - Note: Reference audio language should match target

3. **Experiment with parameters**
   - Try different speeds (0.5x - 2.0x)
   - Test with different text lengths

4. **Run tests**
   ```bash
   cd backend
   pytest  # Run quick tests
   pytest -m slow  # Run all tests including model loading
   ```

### Optional Enhancements

1. **Better audio preprocessing**
   - Add noise reduction
   - Automatic volume normalization

2. **Voice library**
   - Pre-record several voices
   - Build a selection interface

3. **Batch processing**
   - Generate multiple sentences at once
   - Combine into single audio file

4. **Deploy to cloud**
   - Modal.com for GPU inference
   - Vercel for frontend

## Getting Help

1. **Check logs**
   ```bash
   # Backend logs
   tail -f backend/logs/app_*.log
   ```

2. **Test API directly**
   ```bash
   # Test with curl
   curl -X POST "http://localhost:8000/api/v1/tts/generate" \
     -F "text=Hello world" \
     -F "reference_audio=@/path/to/audio.wav" \
     -F "language=en" \
     --output test_output.wav
   ```

3. **Check system resources**
   ```bash
   # Monitor memory/CPU
   top
   # Press 'q' to quit
   ```

## Summary

You now have a fully functional voice cloning TTS system running locally on your M2 MacBook Air!

**Services running**:
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Frontend: http://localhost:3000

**Key files**:
- Backend code: `backend/app/`
- Test interface: `frontend/index.html`
- Logs: `backend/logs/`
- Generated audio: `backend/outputs/`

Enjoy experimenting with voice cloning! 🎙️
