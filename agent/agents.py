"""
Specialized Agent Handlers for Arthiq Universal Voice AI Assistant.
Implements:
- RideAgent
- GroceryAgent
- FoodAgent
- OrderTrackingAgent
- GreetingHandler
- GeneralAssistantAgent
"""
import time
from typing import Any, Optional
from sqlalchemy.orm import Session
from agent.schema import IntentResult
from agent.memory import ConversationSession
from integrations.manager import integration_manager
from tools.cart_tools import add_to_cart, get_cart_details, clear_cart
from tools.order_tools import list_user_orders, create_order_from_cart
from tools.ride_tools import book_ride, list_user_rides
from voice.templates import say
from db.models import ActivityLog, User
from agent.llm import chat_conversational


class RideAgent:
    @staticmethod
    def handle(db: Session, session: ConversationSession, result: IntentResult) -> dict[str, Any]:
        session.active_service = "ride"
        ent = result.entities

        # Update session with any extracted pickup/destination
        if ent.destination:
            session.destination_location = ent.destination
        if ent.pickup:
            session.pickup_location = ent.pickup
        elif not session.pickup_location:
            # Check user's live detected location from DB if available
            user_rec = db.get(User, session.user_id) if session.user_id else None
            if user_rec and user_rec.current_location_name:
                session.pickup_location = user_rec.current_location_name
            else:
                session.pickup_location = "Vijay Nagar, Indore"

        # 1. Check if destination is missing
        if not session.destination_location:
            reply = "बिल्कुल! आपको कहाँ से कहाँ तक जाना है?"
            if session.language == "en-IN":
                reply = "Sure! Where would you like to travel to and from?"
            elif session.language != "hi-IN" and not any('\u0900' <= ch <= '\u097f' for ch in result.raw_query):
                reply = "Bilkul! Aapko kahan se kahan tak jana hai?"
            return {
                "state": "ask_destination",
                "agent": "RideAgent",
                "reply": reply,
                "data": {"pickup": session.pickup_location}
            }

        # 3. Both pickup and destination are known: get quotes
        pickup = session.pickup_location
        dest = session.destination_location
        estimates = integration_manager.get_ride_estimates(pickup, dest, ent.provider)
        if not estimates:
            return {
                "state": "error",
                "agent": "RideAgent",
                "reply": f"Sorry, {dest} ke liye koi ride nahi mili.",
                "data": None
            }

        # Select best option
        best = estimates[0]
        if ent.ride_category:
            cat = ent.ride_category.lower()
            matching = [e for e in estimates if cat in e.category.lower()]
            if matching:
                best = matching[0]

        session.set_pending("book_ride", {
            "provider_code": best.provider_code,
            "provider_name": best.provider_name,
            "ride_category": best.category,
            "pickup": pickup,
            "destination": dest,
            "fare": best.estimated_fare,
            "eta": best.eta_mins
        })

        reply = say(
            session.language, "ride_options",
            pickup=pickup,
            destination=dest,
            provider=f"{best.provider_name} ({best.category})",
            fare=best.estimated_fare,
            eta=best.eta_mins
        )

        return {
            "state": "confirm_needed",
            "agent": "RideAgent",
            "reply": reply,
            "data": {
                "selected_ride": best.__dict__,
                "all_options": [e.__dict__ for e in estimates],
                "pickup": pickup,
                "destination": dest
            }
        }


class GroceryAgent:
    @staticmethod
    def handle(db: Session, session: ConversationSession, result: IntentResult) -> dict[str, Any]:
        session.active_service = "grocery"
        ent = result.entities
        lang = session.language

        # Update session memory
        if ent.product:
            session.current_product = ent.product
        if ent.brand:
            session.current_brand = ent.brand
        if ent.quantity:
            session.current_quantity = ent.quantity

        # 1. If user just asked for milk with no brand & no quantity: ask focused clarification
        if result.intent == "SEARCH_GROCERY" and ent.product == "milk" and not session.current_brand and not session.current_quantity:
            reply = "ज़रूर! आपको कौन-सा दूध ब्रांड चाहिए? अमूल या मदर डेयरी?"
            if session.language == "en-IN":
                reply = "Sure! Which milk brand would you like? Amul or Mother Dairy?"
            elif session.language != "hi-IN" and not any('\u0900' <= ch <= '\u097f' for ch in result.raw_query):
                reply = "Zaroor! Aapko kaun-sa doodh brand chahiye? Amul ya Mother Dairy?"
            return {
                "state": "clarify_brand",
                "agent": "GroceryAgent",
                "reply": reply,
                "data": {"product": "milk"}
            }

        # 2. If brand is specified but quantity is missing (in multi-turn clarification)
        if session.current_brand and not session.current_quantity and result.intent != "ADD_TO_CART":
            reply = f"{session.current_brand} milk ke liye kitni quantity chahiye? Jaise 1 litre ya 500ml?"
            if lang == "hi-IN":
                reply = f"{session.current_brand} दूध के लिए कितनी मात्रा चाहिए? जैसे 1 लीटर या 500 मिलीलीटर?"
            return {
                "state": "clarify_quantity",
                "agent": "GroceryAgent",
                "reply": reply,
                "data": {"product": session.current_product, "brand": session.current_brand}
            }

        # 3. Add to Cart / Find Items
        added_items = []
        search_terms = []
        if session.current_brand and session.current_product:
            search_terms.append(f"{session.current_brand} {session.current_product}")
        elif session.current_product:
            search_terms.extend([p.strip() for p in session.current_product.split(",")])
        else:
            search_terms.append(result.raw_query)

        for term in search_terms:
            items = integration_manager.search_groceries(db, term, ent.provider)
            if not items and session.current_product:
                items = integration_manager.search_groceries(db, session.current_product, ent.provider)
            if items:
                best = items[0]
                add_to_cart(db, session.user_id, best.id, 1)
                added_items.append({"id": best.id, "name": best.name, "price": best.price, "qty": 1})

        if added_items:
            session.last_items = added_items
            cart = get_cart_details(db, session.user_id)
            session.set_pending("checkout_order", {"cart": cart})

            summary = ", ".join(f"{it['qty']}x {it['name']}" for it in added_items)
            provider_name = cart["provider"]["name"] if cart["provider"] else "Blinkit"
            reply = say(lang, "confirm_order", provider=provider_name, summary=summary, total=cart["total"])

            return {
                "state": "confirm_needed",
                "agent": "GroceryAgent",
                "reply": reply,
                "data": {"cart": cart}
            }

        return {
            "state": "not_found",
            "agent": "GroceryAgent",
            "reply": f"Maaf kijiye, '{result.raw_query}' ke liye koi grocery item nahi mila.",
            "data": None
        }


class FoodAgent:
    @staticmethod
    def handle(db: Session, session: ConversationSession, result: IntentResult) -> dict[str, Any]:
        session.active_service = "food"
        ent = result.entities
        lang = session.language

        # Find items by product name or search term
        terms = [t.strip() for t in ent.product.split(",")] if ent.product else [result.raw_query]
        items_found = []
        for term in terms:
            items = integration_manager.search_food(db, term, ent.provider)
            if items:
                items_found.extend(items)

        if not items_found:
            return {
                "state": "not_found",
                "agent": "FoodAgent",
                "reply": say(lang, "err_not_found", query=result.raw_query),
                "data": None
            }

        # 1. If explicit SEARCH_FOOD (user wants to browse/search before adding)
        if result.intent == "SEARCH_FOOD" and "search" in result.raw_query.lower():
            best = items_found[0]
            session.last_items = [{"id": best.id, "name": best.name, "price": best.price, "qty": 1}]
            reply = f"{best.provider_name} par {best.name} ₹{best.price} mein available hai. Kya main ise cart mein add kar doon?"
            if lang == "hi-IN":
                reply = f"{best.provider_name} पर {best.name} ₹{best.price} में उपलब्ध है। क्या मैं इसे कार्ट में जोड़ दूँ?"
            return {
                "state": "food_found",
                "agent": "FoodAgent",
                "reply": reply,
                "data": {"item": best.__dict__}
            }

        # 2. Add to cart & calculate total for order placement
        added_items = []
        for item in items_found[:2]:
            add_to_cart(db, session.user_id, item.id, 1)
            added_items.append({"id": item.id, "name": item.name, "price": item.price, "qty": 1})

        session.last_items = added_items
        cart = get_cart_details(db, session.user_id)
        session.set_pending("checkout_order", {"cart": cart})

        summary = ", ".join(f"{it['qty']}x {it['name']}" for it in added_items)
        provider_name = cart["provider"]["name"] if cart["provider"] else "Swiggy"
        reply = say(lang, "confirm_order", provider=provider_name, summary=summary, total=cart["total"])

        return {
            "state": "confirm_needed",
            "agent": "FoodAgent",
            "reply": reply,
            "data": {"cart": cart}
        }


class OrderTrackingAgent:
    @staticmethod
    def handle(db: Session, session: ConversationSession, result: IntentResult) -> dict[str, Any]:
        lang = session.language
        if result.intent == "TRACK_RIDE":
            rides = list_user_rides(db, session.user_id, limit=1)
            if rides:
                r = rides[0]
                reply = say(lang, "ride_status", status=r.status, eta=r.estimated_arrival_mins)
                return {"state": "tracking", "agent": "OrderTrackingAgent", "reply": reply, "data": {"type": "ride", "ride": r.booking_number}}
            return {"state": "not_found", "agent": "OrderTrackingAgent", "reply": "Aapki koi active ride nahi hai.", "data": None}

        # Otherwise track food/grocery order
        orders = list_user_orders(db, session.user_id, limit=1)
        if orders:
            o = orders[0]
            reply = say(lang, "order_status", order_id=o.order_number, status=o.status)
            return {"state": "tracking", "agent": "OrderTrackingAgent", "reply": reply, "data": {"type": "order", "order": o.order_number}}

        return {"state": "not_found", "agent": "OrderTrackingAgent", "reply": "Aapka koi active order nahi mila.", "data": None}


class GreetingHandler:
    @staticmethod
    def handle(session: ConversationSession, result: Optional[IntentResult] = None) -> dict[str, Any]:
        lang = session.language
        raw = result.raw_query.lower() if result else ""
        is_hindi = (lang == "hi-IN") or any('\u0900' <= ch <= '\u097f' for ch in (result.raw_query if result else ""))

        if any(w in raw for w in ["how are you", "kaise ho", "kya haal", "कैसे", "हाल"]):
            if is_hindi:
                reply = "नमस्ते! मैं बिल्कुल ठीक हूँ, धन्यवाद। आप कैसे हैं और आज मैं आपकी क्या मदद करूँ?"
            elif lang == "en-IN":
                reply = "Hello! I'm doing great, thank you. How can I help you today?"
            else:
                reply = "Namaste! Main badhiya hoon, thank you. Aap kaise hain aur aaj main aapki kya madad karoon?"
        else:
            if is_hindi:
                reply = "नमस्ते! आज मैं आपकी किस काम में मदद कर सकता हूँ?"
            elif lang == "en-IN":
                reply = "Hello! How can I help you today?"
            else:
                reply = "Namaste! Aaj main aapki kis kaam mein madad kar sakta hoon?"

        return {"state": "greeting", "agent": "GreetingHandler", "reply": reply, "data": None}


class GeneralAssistantAgent:
    @staticmethod
    def handle(session: ConversationSession, result: IntentResult) -> dict[str, Any]:
        raw = result.raw_query
        norm = result.normalized_query
        lang = session.language
        is_hindi = (lang == "hi-IN") or any('\u0900' <= ch <= '\u097f' for ch in raw)

        # 1. Weather Query
        if result.intent == "WEATHER_QUERY" or any(w in norm for w in ["weather", "mausam"]) or any(w in raw.lower() for w in ["मौसम", "weather"]):
            if is_hindi:
                reply = "आज मौसम साफ और सुहावना है। क्या आप किसी विशेष शहर का मौसम जानना चाहते हैं?"
            elif lang == "en-IN":
                reply = "The weather is pleasant and clear today. Which city's weather would you like to know?"
            else:
                reply = "Aaj ka mausam saaf aur pleasant hai. Kya aap kisi specific city ka mausam janna chahte hain?"
            return {"state": "weather", "agent": "GeneralAssistantAgent", "reply": reply, "data": None}

        # 2. Hunger Query
        if result.intent == "HUNGER_QUERY" or any(b in norm for b in ["hunger", "bhookh", "hungry"]) or "भूख" in raw:
            session.active_service = "food"
            if is_hindi:
                reply = "कुछ अच्छा खाने का ऑर्डर करना चाहेंगे? आपको क्या पसंद है?"
            elif lang == "en-IN":
                reply = "Would you like to order something delicious? What are you craving today?"
            else:
                reply = "Kuch accha khane ka order karna chahenge? Aapko kya pasand hai?"
            return {"state": "hunger", "agent": "GeneralAssistantAgent", "reply": reply, "data": None}

        # 2b. Name / Identity Query
        if any(q in norm or q in raw.lower() for q in ["naam kya", "name", "who are you", "koun ho", "kon ho", "नाम क्या"]):
            if is_hindi:
                reply = "मेरा नाम बोलोभारत (BoloBharat) है। मैं आपका पर्सनल वॉयस एआई असिस्टेंट हूँ।"
            elif lang == "en-IN":
                reply = "My name is BoloBharat. I am your personal voice AI assistant."
            else:
                reply = "Mera naam BoloBharat hai. Main aapka personal voice AI assistant hoon."
            return {"state": "identity", "agent": "GeneralAssistantAgent", "reply": reply, "data": None}

        # 3. Dynamic Sarvam Conversational LLM with Session History
        history = session.get_recent_history(6)
        reply = chat_conversational(history, raw, language=lang)
        return {"state": "general", "agent": "GeneralAssistantAgent", "reply": reply, "data": None}
