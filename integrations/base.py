from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Any


class ProviderMode(str, Enum):
    REAL = "REAL"
    DEMO = "DEMO"
    UNAVAILABLE = "UNAVAILABLE"


@dataclass
class SearchResultItem:
    id: int
    name: str
    provider_code: str
    provider_name: str
    price: float
    original_price: Optional[float] = None
    category: str = "food"
    unit: str = "piece"
    store_name: str = ""
    rating: float = 4.5
    image_url: Optional[str] = None
    is_veg: bool = True
    eta_mins: int = 25
    mode: str = "DEMO"


@dataclass
class RideFareEstimate:
    provider_code: str
    provider_name: str
    category: str  # Auto, Bike, Mini, Sedan, Premier
    estimated_fare: float
    eta_mins: int
    distance_km: float = 8.5
    mode: str = "DEMO"


class BaseIntegration:
    def __init__(self, code: str, name: str, category: str, mode: ProviderMode = ProviderMode.DEMO):
        self.code = code
        self.name = name
        self.category = category
        self.mode = mode

    def is_available(self) -> bool:
        return self.mode != ProviderMode.UNAVAILABLE
