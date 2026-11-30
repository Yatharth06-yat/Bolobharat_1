import json
import os
import re
import httpx
from dotenv import load_dotenv

load_dotenv()
MODEL = os.getenv("SARVAM_LLM_MODEL", "sarvam-105b")
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "")


class LLMError(Exception):
    pass


def _parse_json(text: str) -> dict:
    text = re.sub(r"```(?:json)?", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no JSON in reply")
    return json.loads(text[start:end + 1])


def chat_json(system: str, user: str, max_tokens: int = 1200, attempts: int = 2) -> dict:
    """
    Direct HTTPX call to Sarvam OpenAI-compatible completions endpoint.
    Ultra-low latency, no heavy dependencies required.
    """
    if not SARVAM_API_KEY:
        raise LLMError("SARVAM_API_KEY not set")

    headers = {
        "Authorization": f"Bearer {SARVAM_API_KEY}",
        "api-subscription-key": SARVAM_API_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user}
        ],
        "temperature": 0.1,
        "max_tokens": max_tokens
    }

    last_err = None
    for _ in range(attempts):
        try:
            with httpx.Client(timeout=8.0) as client:
                resp = client.post("https://api.sarvam.ai/v1/chat/completions", json=payload, headers=headers)
                if resp.status_code == 200:
                    data = resp.json()
                    content = data["choices"][0]["message"]["content"]
                    return _parse_json(content)
                else:
                    last_err = f"Status {resp.status_code}: {resp.text}"
        except Exception as e:
            last_err = e

    raise LLMError(str(last_err))


SYSTEM_CONVERSATIONAL_PROMPT = """You are BoloBharat (बोलोभारत), a smart, polite, and helpful multilingual personal voice assistant.
Core Rules:
- Your name is BoloBharat (बोलोभारत). If the user asks your name or who you are, introduce yourself as BoloBharat.
- Communicate naturally in Hindi, English, and Hinglish.
- Detect the language used by the user and respond in the same language and tone by default.
- Understand conversational context from prior turns.
- Keep spoken replies concise and natural (strictly 1 to 2 sentences maximum).
- Never repeat a generic welcome or advertisement message.
- If the user asks about weather, give a brief friendly reply (e.g. weather is pleasant and clear) and ask which city they want the forecast for.
- If the user is hungry, ask what they'd like to eat (e.g. pizza, burger, biryani, or snacks).
- If the user asks general knowledge or conversational questions, answer accurately and politely.
- Never invent product prices or claim an action was completed without confirmation.
"""


def chat_conversational(
    history: list[dict],
    user_prompt: str,
    language: str = "hi-IN",
    context_hint: str = "",
    max_tokens: int = 150
) -> str:
    """
    Generate conversational dialogue response using Sarvam LLM with context memory.
    Falls back gracefully to intelligent rule-based responses if API is unreachable.
    """
    if SARVAM_API_KEY:
        headers = {
            "Authorization": f"Bearer {SARVAM_API_KEY}",
            "api-subscription-key": SARVAM_API_KEY,
            "Content-Type": "application/json"
        }
        messages = [{"role": "system", "content": SYSTEM_CONVERSATIONAL_PROMPT}]
        if context_hint:
            messages.append({"role": "system", "content": f"Context: {context_hint}"})
        for h in history:
            role = "assistant" if h.get("role") in ("ai", "assistant") else "user"
            messages.append({"role": role, "content": h.get("content", "")})
        messages.append({"role": "user", "content": user_prompt})

        payload = {
            "model": MODEL,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": max_tokens
        }

        try:
            with httpx.Client(timeout=6.0) as client:
                resp = client.post("https://api.sarvam.ai/v1/chat/completions", json=payload, headers=headers)
                if resp.status_code == 200:
                    data = resp.json()
                    msg = data["choices"][0]["message"]
                    reply = msg.get("content") or ""
                    if reply and reply.strip():
                        return reply.strip()
        except Exception:
            pass

    # Intelligent contextual fallback
    prompt_lower = user_prompt.lower()
    is_hindi_script = any('\u0900' <= ch <= '\u097f' for ch in user_prompt)

    if any(w in prompt_lower for w in ["name", "naam", "who are you", "koun ho", "kon ho"]):
        if is_hindi_script:
            return "मेरा नाम बोलोभारत (BoloBharat) है। मैं आपका पर्सनल वॉयस एआई असिस्टेंट हूँ।"
        elif language == "hi-IN":
            return "Mera naam BoloBharat hai. Main aapka personal voice AI assistant hoon."
        return "My name is BoloBharat. I am your personal voice AI assistant."

    if any(w in prompt_lower for w in ["weather", "mausam", "मौसम"]):
        if is_hindi_script:
            return "आज मौसम साफ और सुहावना है। क्या आप किसी विशेष शहर का मौसम जानना चाहते हैं?"
        elif language == "hi-IN" or "kaisa" in prompt_lower or "aaj" in prompt_lower:
            return "Aaj ka mausam saaf aur suhavana hai. Aap kis city ka mausam janna chahte hain?"
        return "The weather is clear and pleasant today. Which city's weather would you like to know?"

    if any(w in prompt_lower for w in ["bhookh", "bhuk", "hungry", "hunger", "भूख"]):
        if is_hindi_script:
            return "कुछ अच्छा खाने का ऑर्डर करना चाहेंगे? आपको क्या पसंद है?"
        elif language == "hi-IN" or "khana" in prompt_lower or "lagi" in prompt_lower:
            return "Kuch accha khane ka order karna chahenge? Aapko kya pasand hai?"
        return "Would you like to order something delicious? What are you craving today?"

    if any(w in prompt_lower for w in ["how are you", "kaise ho", "kya haal"]):
        if is_hindi_script:
            return "नमस्ते! मैं बिल्कुल ठीक हूँ, धन्यवाद। आप कैसे हैं और आज मैं आपकी क्या मदद करूँ?"
        elif language == "hi-IN":
            return "Namaste! Main badhiya hoon, thank you. Aap kaise hain aur aaj main aapki kya madad kar sakta hoon?"
        return "Hello! I am doing great, thank you. How can I help you today?"

    if is_hindi_script:
        return "जी, बताइए मैं आपकी किस प्रकार मदद कर सकता हूँ?"
    elif language == "hi-IN":
        return "Ji, batayein main aapki kis tarah madad kar sakta hoon?"
    return "How can I assist you with your request today?"
