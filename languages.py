from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Language:
    code: str
    name: str
    native: str
    speaker: str = "ritu"


SUPPORTED: dict[str, Language] = {
    "hi-IN": Language("hi-IN", "Hindi", "हिन्दी", "ritu"),
    "en-IN": Language("en-IN", "English", "English", "aditya"),
    "mr-IN": Language("mr-IN", "Marathi", "मराठी", "ritu"),
    "gu-IN": Language("gu-IN", "Gujarati", "ગુજરાતી", "ritu"),
    "bn-IN": Language("bn-IN", "Bengali", "বাংলা", "ritu"),
    "ta-IN": Language("ta-IN", "Tamil", "தமிழ்", "kavitha"),
    "te-IN": Language("te-IN", "Telugu", "తెలుగు", "kavitha"),
    "kn-IN": Language("kn-IN", "Kannada", "ಕನ್ನಡ", "kavitha"),
    "ml-IN": Language("ml-IN", "Malayalam", "മലയാളം", "kavitha"),
    "pa-IN": Language("pa-IN", "Punjabi", "ਪੰਜਾਬੀ", "aditya"),
    "od-IN": Language("od-IN", "Odia", "ଓଡ଼ିଆ", "ritu"),
}


def get_language(code: Optional[str]) -> Language:
    if not code:
        return SUPPORTED["hi-IN"]
    code_clean = code.strip()
    if code_clean in SUPPORTED:
        return SUPPORTED[code_clean]
    base = code_clean.split("-")[0].lower()
    for k, v in SUPPORTED.items():
        if k.split("-")[0].lower() == base:
            return v
    return SUPPORTED["hi-IN"]
