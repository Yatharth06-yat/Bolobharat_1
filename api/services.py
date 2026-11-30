from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from db.session import get_db
from db.models import ServiceProvider, Product
from integrations.manager import integration_manager

router = APIRouter(prefix="/api/services", tags=["Services"])


@router.get("/providers")
def list_providers(category: str = Query(None), db: Session = Depends(get_db)):
    q = db.query(ServiceProvider).filter_by(is_active=True)
    if category:
        q = q.filter_by(category=category)
    providers = q.all()
    return [{
        "id": p.id,
        "name": p.name,
        "code": p.code,
        "category": p.category,
        "logo_icon": p.logo_icon,
        "rating": p.rating,
        "mode": p.mode,
        "description": p.description,
        "official_url": p.official_url
    } for p in providers]


@router.get("/products")
def list_products(
    category: str = Query(None),
    provider_id: int = Query(None),
    q: str = Query(None),
    limit: int = 50,
    db: Session = Depends(get_db)
):
    query = db.query(Product).filter_by(in_stock=True)
    if category:
        query = query.filter_by(category=category)
    if provider_id:
        query = query.filter_by(provider_id=provider_id)
    if q:
        query = query.filter(Product.name.ilike(f"%{q}%") | Product.store_name.ilike(f"%{q}%"))
    products = query.limit(limit).all()
    return [{
        "id": p.id,
        "provider_id": p.provider_id,
        "provider_name": p.provider.name,
        "provider_code": p.provider.code,
        "store_name": p.store_name,
        "name": p.name,
        "description": p.description,
        "category": p.category,
        "subcategory": p.subcategory,
        "brand": p.brand,
        "price": p.price,
        "original_price": p.original_price,
        "unit": p.unit,
        "is_veg": p.is_veg,
        "rating": p.rating,
        "image_url": p.image_url,
        "prep_time_mins": p.preparation_time_mins
    } for p in products]


@router.get("/compare/grocery")
def compare_groceries(q: str = Query(...), db: Session = Depends(get_db)):
    return integration_manager.compare_grocery_prices(db, q)
