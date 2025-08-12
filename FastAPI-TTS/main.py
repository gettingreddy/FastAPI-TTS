from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel
import tempfile
import os
import sys
from typing import Optional, Literal
from enum import Enum

# Now import TTS modules
from TTS.api import TTS
from TTS.utils.synthesizer import Synthesizer

app = FastAPI(title="Coqui TTS API", version="1.0.0")

# Initialize TTS models
eng_tts = None
tel_tts = None
tel_vocoder = None
model_info = {"english": {"status": "not loaded"},
              "telugu": {"status": "not loaded"}}


class Language(str, Enum):
    ENGLISH = "english"
    TELUGU = "telugu"


class TTSRequest(BaseModel):
    text: str
    language: Language = Language.ENGLISH


@app.on_event("startup")
async def startup_event():
    global eng_tts, tel_tts, tel_vocoder, model_info

    # Load English model
    try:
        print("Loading English TTS model...")
        eng_tts = Synthesizer(
            tts_checkpoint="/Users/nikhilreddy/myprojects/FastAPI-TTS/best_model.pth",
            tts_config_path="/Users/nikhilreddy/myprojects/FastAPI-TTS/config.json"
        )
        model_info["english"] = {"status": "loaded", "path": "best_model.pth"}
        print("English TTS model loaded successfully")
    except Exception as e:
        print(f"Error loading English model: {e}")
        eng_tts = None
        model_info["english"] = {"status": "failed", "error": str(e)}

    # Load Telugu model
    try:
        print("Loading Telugu TTS model...")
        # Create a copy of the Telugu config with phoneme conversion disabled
        import json
        import shutil

        # Read the original config
        with open("/Users/nikhilreddy/myprojects/FastAPI-TTS/telugu_config.json", "r") as f:
            tel_config = json.load(f)

        # Disable phoneme conversion
        tel_config["use_phonemes"] = False

        # Save as a temporary config
        temp_config_path = "/Users/nikhilreddy/myprojects/FastAPI-TTS/telugu_config_temp.json"
        with open(temp_config_path, "w") as f:
            json.dump(tel_config, f, indent=4)

        # Load TTS model without vocoder
        tel_tts = Synthesizer(
            tts_checkpoint="/Users/nikhilreddy/myprojects/FastAPI-TTS/telugu_best_model.pth",
            tts_config_path=temp_config_path
        )

        # Try to load corrected Telugu vocoder
        try:
            tel_vocoder = Synthesizer(
                vocoder_checkpoint="/Users/nikhilreddy/myprojects/FastAPI-TTS/voco_best_model.pth",
                vocoder_config="/Users/nikhilreddy/myprojects/FastAPI-TTS/voco_telugu_config.json"
            )
            print("Telugu vocoder loaded successfully with corrected model")
        except Exception as ve:
            print(f"Failed to load Telugu vocoder: {ve}")
            tel_vocoder = None
        model_info["telugu"] = {"status": "loaded",
                                "path": "telugu_best_model.pth"}
        print("Telugu TTS model loaded successfully")
    except Exception as e:
        print(f"Error loading Telugu model: {e}")
        tel_tts = None
        model_info["telugu"] = {"status": "failed", "error": str(e)}


@app.post("/synthesize")
async def synthesize_speech(request: TTSRequest):
    # Select the appropriate model based on language
    if request.language == Language.ENGLISH:
        tts = eng_tts
        lang = "English"
    else:  # Telugu
        tts = tel_tts
        lang = "Telugu"

    if tts is None:
        raise HTTPException(
            status_code=503, detail=f"{lang} TTS model not loaded")

    try:
        # Generate speech using Synthesizer
        if request.language == Language.TELUGU:
            # For Telugu, try vocoder first, fallback to Griffin-Lim
            if tel_vocoder is not None:
                try:
                    # Generate mel-spectrogram first
                    mel = tts.tts(request.text, use_phonemes=False)
                    # Convert to tensor and ensure proper dimensions
                    import torch
                    import numpy as np
                    if isinstance(mel, list):
                        mel = torch.tensor(np.array(mel), dtype=torch.float32)
                    elif isinstance(mel, np.ndarray):
                        mel = torch.tensor(mel, dtype=torch.float32)
                    
                    # Ensure mel has batch dimension
                    if mel.dim() == 2:
                        mel = mel.unsqueeze(0)  # Add batch dimension
                    
                    # Then convert to audio using vocoder
                    wav = tel_vocoder.vocoder_model.inference(mel)
                    if isinstance(wav, torch.Tensor):
                        wav = wav.squeeze().cpu().numpy()
                except Exception as vocoder_error:
                    print(f"Vocoder failed: {vocoder_error}, falling back to Griffin-Lim")
                    wav = tts.tts(request.text, use_phonemes=False)
            else:
                wav = tts.tts(request.text, use_phonemes=False)
        else:
            # For English, use default settings
            wav = tts.tts(request.text)

        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        output_path = temp_file.name
        temp_file.close()

        # Save audio
        tts.save_wav(wav, output_path)

        return FileResponse(
            output_path,
            media_type="audio/wav",
            filename=f"speech_{request.language}.wav"
        )

    except Exception as e:
        print(f"TTS Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
async def root():
    return {"message": "Coqui TTS API is running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "model": model_info}


@app.get("/model")
async def get_model_info():
    return model_info
