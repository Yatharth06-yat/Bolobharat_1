"""
Multilingual Text Normalizer for Indian Languages (Hindi, Hinglish, Marathi, Gujarati, English).
Normalizes Devanagari, Gujarati, and Romanized spellings into standardized semantic tokens.
"""
import re
import unicodedata

# Dictionary mapping Devanagari & phonetic variations to normalized English/Hinglish keys
DEVANAGARI_MAP = {
    # Ride keywords
    "कैब": "cab", "कार": "car", "कारें": "car", "टैक्सी": "taxi", "गाड़ी": "gaadi", "गाडी": "gaadi", "सवारी": "ride", "ऑटो": "auto",
    "ओला": "ola", "उबर": "uber", "रैपिडो": "rapido", "राइड": "ride",
    "एयरपोर्ट": "airport", "हवाईअड्डा": "airport", "हवाई": "airport",
    "स्टेशन": "station", "रेलवे": "railway", "ऑफिस": "office", "दफ्तर": "office",
    "घर": "home", "पिकअप": "pickup", "ड्रॉप": "drop", "डेस्टिनेशन": "destination",
    "ग्वालियर": "gwalior", "भोपाल": "bhopal", "इंदौर": "indore", "दिल्ली": "delhi", "मुंबई": "mumbai",
    "जयपुर": "jaipur", "उज्जैन": "ujjain", "जबलपुर": "jabalpur", "आगरा": "agra", "लखनऊ": "lucknow",
    
    # Grocery keywords
    "दूध": "milk", "दही": "curd", "मक्खन": "butter", "ब्रेड": "bread",
    "अंडा": "egg", "अंडे": "eggs", "अंडों": "eggs", "आटा": "atta",
    "चावल": "rice", "दाल": "dal", "नमक": "salt", "चीनी": "sugar", "शक्कर": "sugar",
    "तेल": "oil", "सब्जी": "vegetable", "सब्जियां": "vegetables", "फल": "fruits",
    "राशन": "grocery", "किराना": "grocery", "सामान": "items",
    "ब्लिंकिट": "blinkit", "ज़ेप्टो": "zepto", "जेप्टो": "zepto", "इंस्टामार्ट": "instamart",
    "अमूल": "amul", "मदर": "mother", "डेयरी": "dairy", "आशीर्वाद": "aashirvaad", "टाटा": "tata",
    
    # Food keywords
    "पिज़्ज़ा": "pizza", "पिज़ा": "pizza", "पिज्जा": "pizza", "बर्गर": "burger",
    "कॉफ़ी": "coffee", "कॉफी": "coffee", "बिरयानी": "biryani", "रोटी": "roti",
    "छोले": "chhole", "भटूरे": "bhature", "चाय": "tea", "खाना": "food", "भोजन": "food",
    "रेस्टोरेंट": "restaurant", "होटल": "hotel", "स्विगी": "swiggy", "ज़ोमैटो": "zomato", "जोमैटो": "zomato",
    "मैकडॉनल्ड्स": "mcdonalds", "मैकडोनाल्ड": "mcdonalds", "डोमिनोज़": "dominos",
    
    # Common Intent Verbs & Desires
    "चाहिए": "chahiye", "मंगाना": "mangao", "मंगाओ": "mangao", "बुक": "book",
    "ऑर्डर": "order", "करो": "karo", "करनी": "karni", "करना": "karna", "कर": "kar", "दो": "do",
    "खोजो": "search", "ढूंढो": "search", "सर्च": "search", "दिखाओ": "dikhao",
    "ट्रैक": "track", "कहाँ": "where", "किधर": "where", "स्थिति": "status",
    "कैंसिल": "cancel", "रद्द": "cancel", "हटाओ": "remove", "जोड़ो": "add",
    "एक": "1", "दो": "2", "तीन": "3", "चार": "4", "पांच": "5",
    "लीटर": "litre", "किलो": "kg", "पैकेट": "packet",
    "हाँ": "haan", "हां": "haan", "नहीं": "nahi", "नमस्ते": "hello", "नमस्कार": "hello", "हेलो": "hello",
    "मौसम": "weather", "भूख": "hunger", "भूखा": "hunger", "भूखी": "hunger",
    "कैसा": "how", "कैसे": "how", "हाल": "condition"
}

# Gujarati mapping
GUJARATI_MAP = {
    "કેબ": "cab", "ટેક્સી": "taxi", "ગાડી": "gaadi", "ઓટો": "auto",
    "દૂધ": "milk", "દહીં": "curd", "માખણ": "butter", "બ્રેડ": "bread", "ઇંડા": "eggs",
    "પીઝા": "pizza", "બર્ગર": "burger", "કોફી": "coffee", "ખોરાક": "food", "જમવાનું": "food",
    "જોઈએ": "chahiye", "બુક": "book", "ઓર્ડર": "order", "નમસ્તે": "hello"
}

# Phonetic spelling normalization for Hinglish variations
PHONETIC_VARIANTS = {
    "doodh": "milk", "dudh": "milk", "dhudh": "milk",
    "makhan": "butter", "makkhan": "butter",
    "ande": "eggs", "anda": "egg",
    "khana": "food", "bhojan": "food",
    "gaadi": "cab", "gadi": "cab", "taxi": "cab",
    "chahiye": "need", "mangao": "order", "mangwana": "order",
    "kitna": "price", "kahan": "where", "kaha": "where",
    "karni": "do", "karna": "do", "karo": "do",
    "mausam": "weather", "mosam": "weather", "weather": "weather",
    "bhookh": "hunger", "bhukh": "hunger", "hungry": "hunger",
    "kaise": "how", "kaisa": "how"
}


def normalize_text(text: str) -> str:
    """
    Cleans, strips diacritics, and normalizes Hindi/Devanagari, Gujarati, and Hinglish terms.
    Returns normalized lowercase string with standardized tokens.
    """
    if not text:
        return ""
    
    # 1. Unicode normalize
    clean = unicodedata.normalize("NFKC", text.strip())
    
    # 2. Replace known Devanagari & Gujarati words with normalized tokens
    # Sort keys by length descending to ensure longer phrases are substituted first
    for dev_word in sorted(DEVANAGARI_MAP.keys(), key=len, reverse=True):
        clean = clean.replace(dev_word, f" {DEVANAGARI_MAP[dev_word]} ")
    for guj_word in sorted(GUJARATI_MAP.keys(), key=len, reverse=True):
        clean = clean.replace(guj_word, f" {GUJARATI_MAP[guj_word]} ")
        
    # 3. Clean punctuation while preserving Indic matras and characters
    clean = "".join(ch if not unicodedata.category(ch).startswith(("P", "S")) else " " for ch in clean.lower())
    tokens = clean.split()
    
    # 4. Apply phonetic normalization for Hinglish tokens
    norm_tokens = []
    for tok in tokens:
        norm_tokens.append(PHONETIC_VARIANTS.get(tok, tok))
        
    return " ".join(norm_tokens)
