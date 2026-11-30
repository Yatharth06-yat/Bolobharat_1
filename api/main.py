import os
import sys
import types
import base64

# Ensure project root is always in sys.path for serverless / cloud environments
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# Alias 'app' in sys.modules so 'from app.xyz' always resolves on Linux / cloud containers
if "app" not in sys.modules:
    try:
        import app
    except ImportError:
        app_mod = types.ModuleType("app")
        app_mod.__path__ = [BASE_DIR]
        sys.modules["app"] = app_mod

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session

from db.session import get_db, init_db
from db.models import User
from db.seed import seed
from languages import SUPPORTED, get_language
from agent.pipeline import handle
from agent.memory import reset_session
from voice.stt import transcribe
from voice.tts import speak
from voice.templates import say

# Import Routers
from api.services import router as services_router
from api.cart import router as cart_router
from api.orders import router as orders_router
from api.rides import router as rides_router
from api.user import router as user_router
from api.activity import router as activity_router
from api.demo import router as demo_router
from api.auth import router as auth_router
from api.admin import router as admin_router

app = FastAPI(
    title="BoloBharat - Universal Voice-First AI Assistant",
    description="One Voice. Every Service. One AI Assistant. Voice-first control for Food (Swiggy, Zomato), Groceries (Blinkit, Zepto, Instamart), and Rides (Ola, Uber, Rapido).",
    version="2.0.0"
)

# Include API routers
app.include_router(services_router)
app.include_router(cart_router)
app.include_router(orders_router)
app.include_router(rides_router)
app.include_router(user_router)
app.include_router(activity_router)
app.include_router(demo_router)
app.include_router(auth_router)
app.include_router(admin_router)

# Mount web directory for static assets
WEB_DIR = os.path.join(BASE_DIR, "web")
if os.path.exists(WEB_DIR):
    app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")

# Initialize database & seed demo data
try:
    init_db()
    seed()
except Exception as e:
    print(f"[Database Initialization Warning] {e}")


# --- HTML Page Routes ---
@app.get("/")
def home():
    return FileResponse(os.path.join(WEB_DIR, "index.html"))


@app.get("/assistant")
def assistant_page():
    return FileResponse(os.path.join(WEB_DIR, "assistant.html"))


@app.get("/dashboard")
def dashboard():
    return FileResponse(os.path.join(WEB_DIR, "dashboard.html"))


@app.get("/services")
def services_page():
    return FileResponse(os.path.join(WEB_DIR, "services.html"))


@app.get("/cart")
def cart_page():
    return FileResponse(os.path.join(WEB_DIR, "cart.html"))


@app.get("/checkout")
def checkout_page():
    return FileResponse(os.path.join(WEB_DIR, "checkout.html"))


@app.get("/orders")
def orders_page():
    return FileResponse(os.path.join(WEB_DIR, "orders.html"))


@app.get("/rides")
def rides_page():
    return FileResponse(os.path.join(WEB_DIR, "rides.html"))


@app.get("/activity")
def activity_page():
    return FileResponse(os.path.join(WEB_DIR, "activity.html"))


@app.get("/settings")
def settings_page():
    return FileResponse(os.path.join(WEB_DIR, "settings.html"))


@app.get("/login")
def login_page():
    return FileResponse(os.path.join(WEB_DIR, "login.html"))


@app.get("/admin")
def admin_page():
    return FileResponse(os.path.join(WEB_DIR, "admin.html"))


# --- Voice & Language Routes ---
@app.get("/languages")
def languages():
    return [{"code": l.code, "name": l.name, "native": l.native, "speaker": l.speaker} for l in SUPPORTED.values()]


class TextIn(BaseModel):
    user_id: int = 1
    text: str
    language: Optional[str] = None


def _process_turn(db: Session, user_id: int, transcript: str, language_hint: Optional[str] = None):
    user = db.get(User, user_id)
    lang = language_hint or (user.preferred_language if user else "hi-IN")

    result = handle(db, user_id, transcript, session_key=f"user_{user_id}", language_hint=lang)
    target_lang = result.get("language", lang)

    audio_b64 = None
    reply_text = result.get("reply", "")
    if reply_text:
        try:
            audio_bytes = speak(reply_text, target_lang)
            if audio_bytes:
                audio_b64 = base64.b64encode(audio_bytes).decode()
        except Exception as e:
            print(f"[Turn TTS Warning] {e}")

    return {
        "transcript": transcript,
        "language": target_lang,
        "audio_b64": audio_b64,
        **result
    }


@app.post("/voice/turn")
def voice_turn(
    audio: UploadFile = File(...),
    user_id: int = Form(1),
    language: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    try:
        audio_bytes = audio.file.read()
        transcript, detected_lang = transcribe(audio_bytes, language_hint=language or "hi-IN")
    except Exception as e:
        raise HTTPException(502, f"Speech recognition failed: {e}")

    effective_lang = detected_lang if detected_lang and detected_lang != "unknown" else (language or "hi-IN")
    turn_res = _process_turn(db, user_id, transcript, language_hint=effective_lang)
    turn_res["detected_language"] = detected_lang
    return turn_res


@app.post("/text/turn")
def text_turn(body: TextIn, db: Session = Depends(get_db)):
    return _process_turn(db, body.user_id, body.text, language_hint=body.language)


class TTSRequest(BaseModel):
    text: str
    language: str = "hi-IN"


@app.post("/voice/tts")
def tts_endpoint(body: TTSRequest):
    try:
        audio_bytes = speak(body.text, body.language)
        if audio_bytes:
            return {"audio_b64": base64.b64encode(audio_bytes).decode(), "success": True}
        return {"audio_b64": None, "success": False, "note": "Use client Web Speech API"}
    except Exception as e:
        return {"audio_b64": None, "error": str(e), "success": False}


@app.post("/session/reset")
def session_reset(user_id: int = 1):
    reset_session(f"user_{user_id}")
    return {"ok": True, "message": "Conversation session reset successfully"}
