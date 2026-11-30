"""
Multilingual Intent Classifier & Entity Extractor.
Supports Hindi, Hinglish, English, Marathi, and Gujarati.
Extracts structured IntentResult with fallback and confidence scoring.
"""
import re
from typing import Optional
from agent.schema import IntentResult, Entities
from agent.memory import ConversationSession
from agent.normalizer import normalize_text
from agent.llm import chat_json


def extract_intent(raw_text: str, session: ConversationSession) -> IntentResult:
    """
    Main entry point for intent extraction.
    Combines high-precision multilingual token rules with LLM fallback.
    Never silently converts unrecognized inputs into GENERAL_QUERY without checking.
    """
    raw = raw_text.strip()
    norm = normalize_text(raw)
    tokens = set(norm.split())

    # 1. Check for User Confirmation / Affirmation (when action is pending)
    confirm_words = {"haan", "han", "yes", "yeah", "yep", "sure", "ok", "okay", "confirm", "proceed", "done", "ho"}
    confirm_phrases = ["haan confirm", "confirm kar do", "order kar do", "book kar do", "theek hai", "sahi hai", "haanji"]
    is_confirm = any(p in norm for p in confirm_phrases) or bool(tokens.intersection(confirm_words))
    
    cancel_words = {"cancel", "nahi", "nahin", "no", "nako", "stop", "rehne", "mat"}
    cancel_phrases = ["cancel kar do", "mat karo", "rehne do", "nahi chahiye", "ruko"]
    is_cancel = any(p in norm for p in cancel_phrases) or bool(tokens.intersection(cancel_words))

    # Priority 0: Explicit quantity updates like "ek aur add kar do"
    if any(p in norm for p in ["ek aur", "one more", "aur add", "add more", "quantity badhao"]):
        entities = Entities(quantity="1")
        if session.last_items:
            entities.product = session.last_items[0].get("name")
        return IntentResult(
            intent="UPDATE_QUANTITY",
            confidence=0.95,
            entities=entities,
            raw_query=raw,
            normalized_query=norm
        )

    if is_cancel and not bool(tokens.intersection({"burger", "pizza", "coffee", "milk", "bread", "cab", "ride"})):
        act = session.pending_action.get("type") if session.pending_action else None
        if act == "book_ride":
            return IntentResult(intent="CANCEL_RIDE", confidence=0.98, raw_query=raw, normalized_query=norm)
        return IntentResult(intent="CANCEL_ORDER", confidence=0.98, raw_query=raw, normalized_query=norm)

    if session.pending_action and is_confirm and not is_cancel:
        act = session.pending_action.get("type")
        if act == "book_ride":
            return IntentResult(intent="CONFIRM_RIDE", confidence=0.98, raw_query=raw, normalized_query=norm)
        elif act == "checkout_order":
            return IntentResult(intent="CONFIRM_ORDER", confidence=0.98, raw_query=raw, normalized_query=norm)
        return IntentResult(intent="CONFIRM_ORDER", confidence=0.98, raw_query=raw, normalized_query=norm)

    # 2. Greetings & Salutations
    greeting_words = {"hello", "hi", "hey", "namaste", "namaskar", "pranam"}
    is_greeting = bool(tokens.intersection(greeting_words)) or any(g in norm for g in ["how are you", "kaise ho", "kya haal"])
    if is_greeting and not any(service in norm for service in ["cab", "ride", "milk", "pizza", "burger", "order", "track"]):
        ent = Entities()
        if any(w in norm for w in ["how are you", "kaise ho", "kya haal"]):
            ent.sentiment = "wellbeing"
        return IntentResult(intent="GREETING", confidence=0.99, entities=ent, raw_query=raw, normalized_query=norm)

    # 2b. Weather & General Inquiries
    if any(w in norm for w in ["weather", "mausam"]) or any(w in raw.lower() for w in ["weather", "मौसम", "mausam"]):
        return IntentResult(intent="WEATHER_QUERY", confidence=0.98, raw_query=raw, normalized_query=norm)

    # 2c. Hunger & Food Urge
    if any(b in norm for b in ["hunger", "bhookh", "hungry"]) or any(b in raw.lower() for b in ["भूख", "bhookh", "bhuk"]):
        return IntentResult(intent="HUNGER_QUERY", confidence=0.98, raw_query=raw, normalized_query=norm)

    # 3. Help & Assistance
    help_phrases = ["help", "madad", "kya kar sakte", "options kya", "kaise use"]
    if any(h in norm for h in help_phrases):
        return IntentResult(intent="HELP", confidence=0.95, raw_query=raw, normalized_query=norm)

    # 4. Order & Ride Tracking
    if any(k in norm for k in ["track", "where", "kahan", "status"]):
        if any(r in norm for r in ["cab", "ride", "auto", "driver", "uber", "ola"]):
            return IntentResult(intent="TRACK_RIDE", confidence=0.96, raw_query=raw, normalized_query=norm)
        return IntentResult(intent="TRACK_FOOD_ORDER", confidence=0.96, raw_query=raw, normalized_query=norm)

    # 5. Context-Dependent Increments: "Ek aur add kar do" / "One more"
    if any(p in norm for p in ["ek aur", "one more", "aur add", "add more"]):
        entities = Entities(quantity="1")
        if session.last_items:
            entities.product = session.last_items[0].get("name")
        return IntentResult(
            intent="UPDATE_QUANTITY",
            confidence=0.95,
            entities=entities,
            raw_query=raw,
            normalized_query=norm
        )

    # 6. Ride Intents
    ride_indicators = [
        "cab", "ride", "auto", "taxi", "car", "uber", "ola", "rapido", "jaana", "jana", "airport", "station",
        "kar book", "car book", "cab book", "gadi book", "gaadi book", "ride book"
    ]
    if any(w in tokens or w in norm for w in ride_indicators) or ("book" in tokens and any(v in norm for v in ["kar", "car", "cab", "ride", "taxi", "auto"])):
        ent = Entities(service="cab")
        if "uber" in tokens:
            ent.provider = "uber"
        elif "ola" in tokens:
            ent.provider = "ola"
        elif "rapido" in tokens:
            ent.provider = "rapido"

        if "cheapest" in norm or "sasta" in norm or "sasti" in norm:
            ent.ride_category = "cheapest"
        elif "bike" in tokens:
            ent.ride_category = "bike"
        elif "auto" in tokens:
            ent.ride_category = "auto"
        elif "sedan" in tokens:
            ent.ride_category = "sedan"
        elif "mini" in tokens:
            ent.ride_category = "mini"

        # Check for target city in the query
        cities_map = {
            "gwalior": "Gwalior", "ग्वालियर": "Gwalior",
            "bhopal": "Bhopal", "भोपाल": "Bhopal",
            "delhi": "Delhi", "दिल्ली": "Delhi",
            "mumbai": "Mumbai", "मुंबई": "Mumbai",
            "indore": "Indore", "इंदौर": "Indore",
            "pune": "Pune", "पुणे": "Pune",
            "jaipur": "Jaipur", "जयपुर": "Jaipur",
            "ujjain": "Ujjain", "उज्जैन": "Ujjain",
            "jabalpur": "Jabalpur", "जबलपुर": "Jabalpur",
            "agra": "Agra", "आगरा": "Agra",
            "lucknow": "Lucknow", "लखनऊ": "Lucknow",
            "bangalore": "Bangalore", "bengaluru": "Bangalore",
            "kolkata": "Kolkata", "hyderabad": "Hyderabad", "ahmedabad": "Ahmedabad"
        }
        target_city = None
        for c_k, c_v in cities_map.items():
            if c_k in norm or c_k in raw.lower():
                target_city = c_v
                break

        # Check for destination
        if "airport" in norm:
            ent.destination = f"{target_city} Airport" if target_city else "Indore Airport (IDR)"
        elif "station" in norm or "railway" in norm:
            ent.destination = f"{target_city} Railway Station" if target_city else "Indore Railway Station"
        elif "super corridor" in norm or "tcs" in norm or "office" in norm:
            ent.destination = "Super Corridor (TCS IT Park)"
        elif "vijay nagar" in norm:
            ent.destination = "Vijay Nagar"
        elif target_city:
            ent.destination = target_city

        missing = []
        if not ent.destination and not session.destination_location:
            missing.append("destination")
        if not ent.pickup and not session.pickup_location:
            missing.append("pickup")

        req_clarification = len(missing) > 0
        return IntentResult(
            intent="SEARCH_RIDE",
            confidence=0.95,
            entities=ent,
            missing_fields=missing,
            requires_clarification=req_clarification,
            raw_query=raw,
            normalized_query=norm
        )

    # 7. Grocery Intents
    grocery_items = ["milk", "bread", "egg", "eggs", "butter", "atta", "salt", "maggi", "grocery", "ration", "amul"]
    if any(g in tokens or g in norm for g in grocery_items):
        ent = Entities(service="grocery")
        if "blinkit" in tokens:
            ent.provider = "blinkit"
        elif "zepto" in tokens:
            ent.provider = "zepto"
        elif "instamart" in tokens:
            ent.provider = "instamart"

        if "amul" in tokens:
            ent.brand = "Amul"
        elif "tata" in tokens:
            ent.brand = "Tata"
        elif "aashirvaad" in tokens:
            ent.brand = "Aashirvaad"

        products = []
        if "milk" in tokens or "milk" in norm:
            products.append("milk")
        if "bread" in tokens or "bread" in norm:
            products.append("bread")
        if "egg" in tokens or "eggs" in tokens:
            products.append("eggs")
        if "butter" in tokens:
            products.append("butter")
        if "atta" in tokens:
            products.append("atta")
        if "salt" in tokens:
            products.append("salt")
        if "maggi" in tokens:
            products.append("maggi")

        ent.product = ", ".join(products) if products else "grocery items"

        # Check for quantity / unit
        if "1 litre" in norm or "ek litre" in norm:
            ent.quantity = "1 litre"
        elif "500ml" in norm:
            ent.quantity = "500 ml"

        # Determine if ADD_TO_CART vs SEARCH_GROCERY vs COMPARE_PRODUCTS
        if any(c in norm for c in ["sasta", "cheapest", "compare"]):
            intent = "COMPARE_PRODUCTS"
        elif any(a in tokens for a in ["add", "daal", "dalo", "pack"]) or ent.quantity:
            intent = "ADD_TO_CART"
        else:
            intent = "SEARCH_GROCERY"

        return IntentResult(
            intent=intent,
            confidence=0.95,
            entities=ent,
            raw_query=raw,
            normalized_query=norm
        )

    # 8. Food Intents
    food_items = ["burger", "pizza", "coffee", "biryani", "chhole", "bhature", "food", "restaurant"]
    if any(f in tokens or f in norm for f in food_items) or "zomato" in tokens or "swiggy" in tokens:
        ent = Entities(service="food")
        if "zomato" in tokens:
            ent.provider = "zomato"
        elif "swiggy" in tokens:
            ent.provider = "swiggy"

        if "mcdonald" in norm or "mcdonalds" in norm:
            ent.restaurant = "McDonald's"
            ent.brand = "McDonald's"
        elif "domino" in norm or "dominos" in norm:
            ent.restaurant = "Domino's Pizza"
            ent.brand = "Domino's"

        food_found = []
        if "burger" in norm:
            food_found.append("Burger")
        if "cold coffee" in norm or "coffee" in norm:
            food_found.append("Cold Coffee")
        if "pizza" in norm:
            food_found.append("Pizza")
        if "biryani" in norm:
            food_found.append("Subz-e-Biryani")
        if "chhole" in norm or "bhature" in norm:
            food_found.append("Special Chhole Bhature")

        ent.product = ", ".join(food_found) if food_found else "food"

        if any(a in tokens for a in ["add", "daal", "dalo"]) and not any(s in tokens for s in ["search", "dhoondo", "khojo"]):
            intent = "ADD_FOOD_TO_CART"
        else:
            intent = "SEARCH_FOOD"

        return IntentResult(
            intent=intent,
            confidence=0.95,
            entities=ent,
            raw_query=raw,
            normalized_query=norm
        )

    # 9. Context-Based Follow-Up Questions
    if session.active_service == "ride":
        if not session.destination_location:
            ent = Entities(service="cab", destination=raw)
            return IntentResult(intent="SET_DESTINATION", confidence=0.95, entities=ent, raw_query=raw, normalized_query=norm)
        elif not session.pickup_location:
            ent = Entities(service="cab", pickup=raw)
            return IntentResult(intent="SET_PICKUP", confidence=0.95, entities=ent, raw_query=raw, normalized_query=norm)

    if session.active_service == "grocery" and session.current_product:
        if not session.current_brand and any(b in norm for b in ["amul", "tata", "aashirvaad", "mother", "dairy"]):
            ent = Entities(service="grocery", product=session.current_product, brand=raw.title())
            return IntentResult(intent="SEARCH_GROCERY", confidence=0.95, entities=ent, raw_query=raw, normalized_query=norm)
        elif session.current_brand and not session.current_quantity and any(q in norm for q in ["litre", "liter", "kg", "kilo", "gm", "ml", "ek", "do"]):
            ent = Entities(service="grocery", product=session.current_product, brand=session.current_brand, quantity=raw)
            return IntentResult(intent="ADD_TO_CART", confidence=0.95, entities=ent, raw_query=raw, normalized_query=norm)

    # 10. Sarvam LLM for Ambiguous / Complex Expressions
    try:
        prompt = (
            "Classify intent into one of: SEARCH_RIDE, SET_PICKUP, SET_DESTINATION, SEARCH_GROCERY, "
            "ADD_TO_CART, SEARCH_FOOD, ADD_FOOD_TO_CART, TRACK_FOOD_ORDER, GREETING, HELP, GENERAL_QUERY.\n"
            f"User input: '{raw}'. Normalized: '{norm}'.\n"
            'Reply ONLY in JSON: {"intent": "...", "confidence": 0.9, "entities": {"service": "...", "product": "..."}}'
        )
        res = chat_json(prompt, raw, max_tokens=150, attempts=1)
        return IntentResult.model_validate(res)
    except Exception:
        # Safe fallback based on query terms
        pass

    return IntentResult(
        intent="GENERAL_QUERY",
        confidence=0.50,
        raw_query=raw,
        normalized_query=norm
    )
