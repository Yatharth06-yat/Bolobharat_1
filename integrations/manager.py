from typing import Optional
from sqlalchemy.orm import Session
from integrations.base import SearchResultItem, RideFareEstimate, ProviderMode
from integrations.food import SwiggyAdapter, ZomatoAdapter
from integrations.grocery import BlinkitAdapter, ZeptoAdapter, InstamartAdapter
from integrations.rides import OlaAdapter, UberAdapter, RapidoAdapter


class IntegrationManager:
    def __init__(self):
        self.food_adapters = {
            "swiggy": SwiggyAdapter(),
            "zomato": ZomatoAdapter()
        }
        self.grocery_adapters = {
            "blinkit": BlinkitAdapter(),
            "zepto": ZeptoAdapter(),
            "instamart": InstamartAdapter()
        }
        self.ride_adapters = {
            "ola": OlaAdapter(),
            "uber": UberAdapter(),
            "rapido": RapidoAdapter()
        }

    def search_food(self, db: Session, query: str, provider_code: Optional[str] = None) -> list[SearchResultItem]:
        results = []
        if provider_code and provider_code in self.food_adapters:
            results.extend(self.food_adapters[provider_code].search_items(db, query))
        if not results:
            for adapter in self.food_adapters.values():
                results.extend(adapter.search_items(db, query))
        return results

    def search_groceries(self, db: Session, query: str, provider_code: Optional[str] = None) -> list[SearchResultItem]:
        results = []
        if provider_code and provider_code in self.grocery_adapters:
            results.extend(self.grocery_adapters[provider_code].search_items(db, query))
        if not results:
            for adapter in self.grocery_adapters.values():
                results.extend(adapter.search_items(db, query))
        return results

    def compare_grocery_prices(self, db: Session, query: str) -> list[dict]:
        """Compares prices for a grocery query across all grocery providers."""
        all_items = self.search_groceries(db, query)
        comparison = []
        for it in all_items:
            comparison.append({
                "id": it.id,
                "name": it.name,
                "provider": it.provider_name,
                "price": it.price,
                "original_price": it.original_price,
                "savings": round(it.original_price - it.price, 2) if it.original_price else 0,
                "unit": it.unit,
                "brand": getattr(it, "brand", ""),
                "rating": it.rating,
                "mode": it.mode
            })
        comparison.sort(key=lambda x: x["price"])
        return comparison

    def get_ride_estimates(self, pickup: str, destination: str, preferred_provider: Optional[str] = None) -> list[RideFareEstimate]:
        estimates = []
        if preferred_provider and preferred_provider in self.ride_adapters:
            estimates.extend(self.ride_adapters[preferred_provider].get_estimates(pickup, destination))
        else:
            for adapter in self.ride_adapters.values():
                estimates.extend(adapter.get_estimates(pickup, destination))
        estimates.sort(key=lambda x: x.estimated_fare)
        return estimates


integration_manager = IntegrationManager()
