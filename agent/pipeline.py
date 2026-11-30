"""
Agent Orchestration Pipeline & Router with Context Memory and Debug Logging.
Routes requests to specialized agents: RideAgent, GroceryAgent, FoodAgent, OrderTrackingAgent,
GreetingHandler, and GeneralAssistantAgent.
"""
import time
import logging
from typing import Optional, Any
from sqlalchemy.orm import Session
from agent.memory import get_session, ConversationSession
from agent.extract import extract_intent
from agent.agents import (
    RideAgent, GroceryAgent, FoodAgent, OrderTrackingAgent,
    GreetingHandler, GeneralAssistantAgent
)
from tools.order_tools import create_order_from_cart
from tools.ride_tools import book_ride
from voice.templates import say
from db.models import ActivityLog

logger = logging.getLogger("arthiq.pipeline")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


def handle(
    db: Session,
    user_id: int,
    transcript: str,
    session_key: str = "default_user",
    language_hint: Optional[str] = None
) -> dict[str, Any]:
    t_start = time.perf_counter()
    session = get_session(session_key, user_id=user_id)
    
    # Auto-detect language script
    if any('\u0900' <= ch <= '\u097f' for ch in transcript):
        session.language = "hi-IN"
    elif any('\u0a80' <= ch <= '\u0aff' for ch in transcript):
        session.language = "gu-IN"
    elif language_hint:
        session.language = language_hint

    lang = session.language
    raw = transcript.strip()

    if not raw:
        return {
            "state": "error",
            "intent": "EMPTY",
            "agent": "None",
            "reply": say(lang, "err_generic"),
            "data": None
        }

    # 1. Intent Extraction & Normalization
    result = extract_intent(raw, session)
    intent = result.intent
    norm = result.normalized_query
    entities = result.entities

    selected_agent = "GeneralAssistantAgent"
    response_payload = None

    # 2. Direct Execution of Confirmations
    if intent in ("CONFIRM_RIDE", "CONFIRM_ORDER") and session.pending_action:
        pending = session.clear_pending()
        act_type = pending["type"]
        payload = pending["payload"]

        if act_type == "book_ride":
            selected_agent = "RideAgent"
            ride = book_ride(
                db, user_id,
                provider_code=payload["provider_code"],
                ride_category=payload["ride_category"],
                pickup_location=payload["pickup"],
                destination_location=payload["destination"],
                estimated_fare=payload["fare"]
            )
            reply = say(
                lang, "ride_confirmed",
                provider=payload["provider_name"],
                driver=ride.driver_name,
                vehicle=f"{ride.vehicle_model} {ride.vehicle_number}",
                otp=ride.otp,
                eta=ride.estimated_arrival_mins
            )
            response_payload = {
                "state": "confirmed",
                "intent": "CONFIRM_RIDE",
                "agent": "RideAgent",
                "reply": reply,
                "data": {
                    "type": "ride",
                    "booking_id": ride.id,
                    "booking_number": ride.booking_number,
                    "provider": payload["provider_name"],
                    "driver": ride.driver_name,
                    "vehicle": f"{ride.vehicle_model} ({ride.vehicle_number})",
                    "otp": ride.otp,
                    "fare": ride.estimated_fare,
                    "eta_mins": ride.estimated_arrival_mins,
                    "mode": "DEMO"
                }
            }
        else:
            selected_agent = "OrderAgent"
            order = create_order_from_cart(db, user_id)
            reply = say(
                lang, "order_placed",
                provider=order.provider.name,
                order_id=order.order_number,
                eta=25
            )
            response_payload = {
                "state": "confirmed",
                "intent": "CONFIRM_ORDER",
                "agent": "OrderAgent",
                "reply": reply,
                "data": {
                    "type": "order",
                    "order_id": order.id,
                    "order_number": order.order_number,
                    "provider": order.provider.name,
                    "total": order.total_amount,
                    "status": order.status,
                    "eta_mins": 25,
                    "mode": "DEMO"
                }
            }

    # 3. Direct Execution of Cancellations
    elif intent in ("CANCEL_RIDE", "CANCEL_ORDER"):
        session.clear_pending()
        selected_agent = "CancellationHandler"
        response_payload = {
            "state": "cancelled",
            "intent": intent,
            "agent": "CancellationHandler",
            "reply": say(lang, "action_cancelled"),
            "data": None
        }

    # 4. Agent Routing
    elif intent in ("SEARCH_RIDE", "SET_PICKUP", "SET_DESTINATION", "COMPARE_RIDES"):
        selected_agent = "RideAgent"
        response_payload = RideAgent.handle(db, session, result)

    elif intent in ("SEARCH_GROCERY", "SEARCH_PRODUCT", "COMPARE_PRODUCTS", "ADD_TO_CART", "UPDATE_QUANTITY"):
        selected_agent = "GroceryAgent"
        response_payload = GroceryAgent.handle(db, session, result)

    elif intent in ("SEARCH_FOOD", "SEARCH_RESTAURANT", "ADD_FOOD_TO_CART"):
        selected_agent = "FoodAgent"
        response_payload = FoodAgent.handle(db, session, result)

    elif intent in ("TRACK_FOOD_ORDER", "TRACK_RIDE"):
        selected_agent = "OrderTrackingAgent"
        response_payload = OrderTrackingAgent.handle(db, session, result)

    elif intent == "GREETING":
        selected_agent = "GreetingHandler"
        response_payload = GreetingHandler.handle(session, result)

    elif intent in ("WEATHER_QUERY", "HUNGER_QUERY"):
        selected_agent = "GeneralAssistantAgent"
        response_payload = GeneralAssistantAgent.handle(session, result)

    else:
        # GENERAL_QUERY or HELP
        selected_agent = "GeneralAssistantAgent"
        response_payload = GeneralAssistantAgent.handle(session, result)

    # 4b. Record Dialog Turn in Memory
    session.add_turn("user", raw, intent=intent)
    session.add_turn("assistant", response_payload.get("reply", ""), intent=intent)

    # 5. Measure Latency & Record Debug Logs
    t_end = time.perf_counter()
    latency_ms = round((t_end - t_start) * 1000, 2)

    logger.info(
        f"[PIPELINE DEBUG] Raw: '{raw}' | Norm: '{norm}' | Lang: {lang} | "
        f"Intent: {intent} (conf: {result.confidence}) | Agent: {selected_agent} | "
        f"Latency: {latency_ms}ms"
    )

    # Record Activity Log in Database
    try:
        act = ActivityLog(
            user_id=user_id,
            action_type="VOICE_COMMAND",
            description=f"[{intent}] User: '{raw}' -> AI: '{response_payload['reply'][:60]}...'",
            metadata_json={
                "intent": intent,
                "confidence": result.confidence,
                "agent": selected_agent,
                "entities": entities.model_dump(),
                "latency_ms": latency_ms
            }
        )
        db.add(act)
        db.commit()
    except Exception as e:
        logger.warning(f"Could not write ActivityLog: {e}")

    # Add execution metadata
    response_payload["intent"] = intent
    response_payload["confidence"] = result.confidence
    response_payload["agent"] = selected_agent
    response_payload["language"] = session.language
    response_payload["latency_ms"] = latency_ms

    return response_payload
