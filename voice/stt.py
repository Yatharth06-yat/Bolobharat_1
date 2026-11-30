import os
import io
import httpx
from typing import Tuple
from dotenv import load_dotenv

load_dotenv()

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "")


def transcribe(audio_bytes: bytes, language_hint: str = "unknown") -> Tuple[str, str]:
    """
    Transcribes audio using Sarvam Saaras:v4 API via HTTPX.
    Falls back gracefully if network is unavailable or credentials missing.
    Returns (transcript, detected_language_code).
    """
    if not audio_bytes:
        return "", language_hint or "hi-IN"

    if SARVAM_API_KEY:
        try:
            with httpx.Client(timeout=8.0) as client:
                files = {"file": ("audio.wav", io.BytesIO(audio_bytes), "audio/wav")}
                data = {"model": "saaras:v4", "mode": "codemix"}
                headers = {"api-subscription-key": SARVAM_API_KEY}
                res = client.post(
                    "https://api.sarvam.ai/speech-to-text",
                    files=files,
                    data=data,
                    headers=headers
                )
                if res.status_code == 200:
                    out = res.json()
                    transcript = out.get("transcript", "").strip()
                    lang = out.get("language_code", language_hint or "hi-IN")
                    if transcript:
                        return transcript, lang
        except Exception as e:
            print(f"[STT] Sarvam API call error: {e}")

    # Fallback: empty transcript indicates client fallback
    return "", language_hint or "hi-IN"
