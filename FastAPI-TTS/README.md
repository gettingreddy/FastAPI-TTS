# FastAPI TTS Server

A simple FastAPI server for Coqui TTS model.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Install espeak-ng (optional - only needed if you want to use phoneme conversion):
   - On macOS: `brew install espeak-ng`
   - On Ubuntu/Debian: `sudo apt-get install espeak-ng`
   - On Windows: Download from [espeak-ng releases](https://github.com/espeak-ng/espeak-ng/releases)
   
   Note: The current configuration bypasses the need for espeak by disabling phoneme conversion for Telugu.

3. Update the model paths in `main.py` if needed.

4. Run the server:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Usage

### Synthesize Speech

#### English (default)
```bash
curl -X POST "http://localhost:8000/synthesize" \
     -H "Content-Type: application/json" \
     -d '{"text": "Hello, this is a test"}' \
     --output speech_english.wav
```

#### Telugu
```bash
curl -X POST "http://localhost:8000/synthesize" \
     -H "Content-Type: application/json" \
     -d '{"text": "నమస్కారం, ఇది ఒక పరీక్ష", "language": "telugu"}' \
     --output speech_telugu.wav
```

## Endpoints

- `GET /` - Root endpoint
- `GET /health` - Health check (shows status of both English and Telugu models)
- `POST /synthesize` - Generate speech from text with optional language parameter (`english` or `telugu`)
- `GET /model` - Get information about loaded models