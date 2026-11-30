"""
Structured Data Schemas for Multilingual Intent Classification and Entity Extraction.
"""
from typing import Optional, Any
from pydantic import BaseModel, Field


class Entities(BaseModel):
    service: Optional[str] = None       # cab, grocery, food
    provider: Optional[str] = None      # swiggy, zomato, blinkit, zepto, instamart, ola, uber, rapido
    pickup: Optional[str] = None
    destination: Optional[str] = None
    product: Optional[str] = None       # milk, bread, eggs, burger, pizza, etc.
    brand: Optional[str] = None         # amul, mcdonalds, dominos, etc.
    quantity: Optional[str] = None      # 1, 2, 1 litre, etc.
    unit: Optional[str] = None          # litre, kg, plate, etc.
    ride_category: Optional[str] = None # auto, bike, mini, sedan, cheapest
    restaurant: Optional[str] = None
    sentiment: Optional[str] = None


class IntentResult(BaseModel):
    intent: str = "GENERAL_QUERY"
    confidence: float = 0.90
    entities: Entities = Field(default_factory=Entities)
    missing_fields: list[str] = Field(default_factory=list)
    requires_clarification: bool = False
    raw_query: str = ""
    normalized_query: str = ""
