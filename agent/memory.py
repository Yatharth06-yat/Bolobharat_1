"""
Conversation Memory & Session Context Manager.
Maintains state across multiple turns without resetting on every request.
"""
import time
from dataclasses import dataclass, field
from typing import Optional, Any


@dataclass
class ConversationSession:
    user_id: int = 1
    language: str = "hi-IN"
    active_service: Optional[str] = None       # "ride", "grocery", "food"
    active_provider: Optional[str] = None      # "swiggy", "blinkit", "ola", etc.
    pickup_location: Optional[str] = None
    destination_location: Optional[str] = None
    current_product: Optional[str] = None      # e.g. "milk"
    current_brand: Optional[str] = None        # e.g. "amul"
    current_quantity: Optional[str] = None     # e.g. "1 litre"
    pending_action: Optional[dict[str, Any]] = None  # Action waiting for yes/no
    last_items: list[dict[str, Any]] = field(default_factory=list)
    last_ride_options: list[dict[str, Any]] = field(default_factory=list)
    history: list[dict[str, str]] = field(default_factory=list)
    conversation_started: bool = False
    last_interaction: float = field(default_factory=time.time)

    def set_pending(self, action_type: str, payload: dict[str, Any]):
        self.pending_action = {"type": action_type, "payload": payload, "time": time.time()}

    def clear_pending(self) -> Optional[dict[str, Any]]:
        action = self.pending_action
        self.pending_action = None
        return action

    def update_touch(self):
        self.last_interaction = time.time()
        self.conversation_started = True

    def add_turn(self, role: str, text: str, intent: Optional[str] = None):
        self.history.append({
            "role": role,
            "content": text,
            "intent": intent or "",
            "time": time.time()
        })
        if len(self.history) > 20:
            self.history = self.history[-20:]

    def get_recent_history(self, n: int = 6) -> list[dict[str, str]]:
        recent = []
        for turn in self.history[-n:]:
            role = "assistant" if turn["role"] == "ai" else turn["role"]
            recent.append({"role": role, "content": turn["content"]})
        return recent


SESSIONS: dict[str, ConversationSession] = {}


def get_session(key: str = "default_user", user_id: int = 1, language: str = "hi-IN") -> ConversationSession:
    if key not in SESSIONS:
        SESSIONS[key] = ConversationSession(user_id=user_id, language=language)
    s = SESSIONS[key]
    s.update_touch()
    return s


def reset_session(key: str = "default_user"):
    if key in SESSIONS:
        del SESSIONS[key]
