from typing import Optional
from integrations.base import BaseIntegration, ProviderMode, SearchResultItem
from db.models import Product, ServiceProvider
from sqlalchemy.orm import Session


class FoodIntegration(BaseIntegration):
    def __init__(self, code: str, name: str, mode: ProviderMode = ProviderMode.DEMO):
        super().__init__(code, name, "food", mode)

    def search_items(self, db: Session, query: str) -> list[SearchResultItem]:
        provider = db.query(ServiceProvider).filter_by(code=self.code).first()
        if not provider:
            return []

        from sqlalchemy import or_, and_
        words = [w.strip().lower() for w in query.split() if len(w.strip()) > 1]
        if not words:
            return []

        conditions = []
        for w in words:
            q = f"%{w}%"
            conditions.append(or_(
                Product.name.ilike(q),
                Product.description.ilike(q),
                Product.store_name.ilike(q),
                Product.subcategory.ilike(q),
                Product.brand.ilike(q)
            ))

        products = db.query(Product).filter(Product.provider_id == provider.id, and_(*conditions)).all()
        if not products:
            products = db.query(Product).filter(Product.provider_id == provider.id, or_(*conditions)).all()

        results = []
        for p in products:
            results.append(SearchResultItem(
                id=p.id,
                name=p.name,
                provider_code=self.code,
                provider_name=self.name,
                price=p.price,
                original_price=p.original_price,
                category="food",
                unit=p.unit,
                store_name=p.store_name,
                rating=p.rating,
                image_url=p.image_url,
                is_veg=p.is_veg,
                eta_mins=p.preparation_time_mins + 10,
                mode=self.mode.value
            ))
        return results


class SwiggyAdapter(FoodIntegration):
    def __init__(self):
        super().__init__("swiggy", "Swiggy", ProviderMode.DEMO)


class ZomatoAdapter(FoodIntegration):
    def __init__(self):
        super().__init__("zomato", "Zomato", ProviderMode.DEMO)
