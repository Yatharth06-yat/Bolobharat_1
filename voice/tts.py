import os
import base64
import httpx
from dotenv import load_dotenv
from languages import get_language

load_dotenv()

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "")


def speak(text: str, language_code: str = "hi-IN") -> bytes:
    """
    Synthesizes speech using Sarvam Bulbul:v3 API.
    Returns audio bytes (WAV/MP3).
    """
    if not text.strip():
        return b""

    lang = get_language(language_code)

    if SARVAM_API_KEY:
        try:
            with httpx.Client(timeout=10.0) as client:
                payload = {
                    "inputs": [text[:500]],
                    "target_language_code": lang.code,
                    "speaker": lang.speaker,
                    "model": "bulbul:v3",
                    "enable_preprocessing": True
                }
                headers = {
                    "api-subscription-key": SARVAM_API_KEY,
                    "Content-Type": "application/json"
                }
                res = client.post(
                    "https://api.sarvam.ai/text-to-speech",
                    json=payload,
                    headers=headers
                )
                if res.status_code == 200:
                    data = res.json()
                    audios = data.get("audios", [])
                    if audios:
                        return base64.b64decode(audios[0])
        except Exception as e:
            print(f"[TTS] Sarvam API error: {e}")

    # In case Sarvam is unavailable (e.g. offline sandbox or rate limit),
    # return empty bytes so the frontend Web Speech API can speak instantly.
    return b""
