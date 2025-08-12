# Bilingual FastAPI TTS Server

A comprehensive FastAPI server supporting both English and Telugu Text-to-Speech using Coqui TTS models with custom vocoder support.

## Features

- 🌐 **Bilingual Support**: English and Telugu TTS models
- 🎤 **Custom Vocoder**: Telugu-specific vocoder for enhanced audio quality
- 🔄 **Fallback System**: Automatic fallback to Griffin-Lim vocoder if custom vocoder fails
- 🖥️ **Web Interface**: Streamlit-based user interface
- 🚀 **REST API**: FastAPI-based REST endpoints
- 📊 **Health Monitoring**: Model status and health check endpoints

## Setup

### Prerequisites

- Python 3.8+
- PyTorch
- Coqui TTS

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/nikhilreddy3888/FastAPI-TTS.git
cd FastAPI-TTS
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Install espeak-ng (optional):**
   - On macOS: `brew install espeak-ng`
   - On Ubuntu/Debian: `sudo apt-get install espeak-ng`
   - On Windows: Download from [espeak-ng releases](https://github.com/espeak-ng/espeak-ng/releases)
   
   *Note: The current configuration bypasses espeak dependency for Telugu by disabling phoneme conversion.*

4. **Add your model files:**
   - Place your English TTS model as `best_model.pth`
   - Place your Telugu TTS model as `telugu_best_model.pth`
   - Place your Telugu vocoder as `voco_best_model.pth`
   - Ensure corresponding config files are present

5. **Run the FastAPI server:**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

6. **Run the Streamlit interface (optional):**
```bash
streamlit run streamlit_app.py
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

## Web Interface

Access the Streamlit web interface at `http://localhost:8501` for an easy-to-use GUI with:
- Language selection (English/Telugu)
- Text input with language-specific placeholders
- Audio playback and download
- Real-time model status

## API Endpoints

### Core Endpoints
- `GET /` - Root endpoint with API information
- `GET /health` - Health check showing status of both language models
- `POST /synthesize` - Generate speech from text
- `GET /model` - Get detailed information about loaded models

### Request Format
```json
{
  "text": "Your text here",
  "language": "english" | "telugu"
}
```

### Response
Returns audio file (WAV format) for download

## Architecture

- **English TTS**: Uses custom trained FastPitch model
- **Telugu TTS**: Uses custom trained FastPitch model with phoneme conversion disabled
- **Telugu Vocoder**: Custom HiFiGAN vocoder for enhanced Telugu audio quality
- **Fallback**: Griffin-Lim vocoder as backup for both languages

## Model Files Structure

```
├── best_model.pth              # English TTS model
├── config.json                 # English TTS config
├── telugu_best_model.pth       # Telugu TTS model
├── telugu_config.json          # Telugu TTS config
├── voco_best_model.pth         # Telugu vocoder model
└── voco_telugu_config.json     # Telugu vocoder config
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License.

## Acknowledgments

- [Coqui TTS](https://github.com/coqui-ai/TTS) for the TTS framework
- FastAPI for the web framework
- Streamlit for the user interface