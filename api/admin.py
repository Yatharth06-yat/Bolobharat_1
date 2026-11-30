import io
import csv
import pandas as pd
from typing import Optional
from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from db.session import get_db
from db.models import User, Product, ServiceProvider

router = APIRouter(prefix="/api/admin", tags=["Admin"])


class ManualProductIn(BaseModel):
    provider_id: int
    name: str
    category: str  # food | grocery | electronics | medicine
    price: float
    original_price: Optional[float] = None
    brand: Optional[str] = None
    unit: str = "piece"
    is_veg: bool = True
    store_name: str = "Admin Store"
    description: Optional[str] = None


@router.get("/summary")
def get_admin_summary(db: Session = Depends(get_db)):
    total_products = db.query(Product).count()
    total_users = db.query(User).count()
    total_providers = db.query(ServiceProvider).count()
    
    # Category counts
    categories = {}
    for p in db.query(Product).all():
        categories[p.category] = categories.get(p.category, 0) + 1
        
    return {
        "total_products": total_products,
        "total_users": total_users,
        "total_providers": total_providers,
        "category_counts": categories
    }


@router.get("/products")
def list_admin_products(limit: int = 50, offset: int = 0, db: Session = Depends(get_db)):
    prods = db.query(Product).order_by(Product.id.desc()).offset(offset).limit(limit).all()
    return [{
        "id": p.id,
        "name": p.name,
        "brand": p.brand,
        "category": p.category,
        "price": p.price,
        "original_price": p.original_price,
        "unit": p.unit,
        "is_veg": p.is_veg,
        "store_name": p.store_name,
        "provider": p.provider.name if p.provider else "Unknown",
        "provider_code": p.provider.code if p.provider else ""
    } for p in prods]


@router.post("/products/manual")
def add_product_manual(body: ManualProductIn, db: Session = Depends(get_db)):
    prov = db.get(ServiceProvider, body.provider_id)
    if not prov:
        raise HTTPException(404, "Service provider not found")
        
    p = Product(
        provider_id=body.provider_id,
        name=body.name.strip(),
        category=body.category.strip().lower(),
        price=body.price,
        original_price=body.original_price or (body.price * 1.15),
        brand=body.brand.strip() if body.brand else None,
        unit=body.unit.strip(),
        is_veg=body.is_veg,
        store_name=body.store_name,
        description=body.description
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return {"status": "success", "product_id": p.id, "name": p.name}


@router.post("/products/upload")
async def upload_products_file(
    file: UploadFile = File(...),
    provider_id: Optional[int] = Form(None),
    db: Session = Depends(get_db)
):
    """
    Accepts CSV or Excel (.xlsx / .xls) and bulk creates or updates inventory items.
    Expected columns: name, category, price, brand, unit, store_name, is_veg, provider_code
    """
    filename = file.filename.lower()
    content = await file.read()
    
    df = None
    try:
        if filename.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(content))
        elif filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(content))
        else:
            raise HTTPException(400, "Supported formats are .csv, .xlsx, or .xls")
    except Exception as e:
        raise HTTPException(400, f"Failed to parse file: {str(e)}")

    if df is None or df.empty:
        raise HTTPException(400, "Uploaded file has no data rows")

    # Normalize column names to lowercase stripped
    df.columns = [str(c).strip().lower() for c in df.columns]
    
    if "name" not in df.columns or "price" not in df.columns:
        raise HTTPException(400, "File must contain at least 'name' and 'price' columns")

    # Map providers by code or default
    prov_map = {p.code.lower(): p.id for p in db.query(ServiceProvider).all()}
    default_prov_id = provider_id or (list(prov_map.values())[0] if prov_map else 1)

    added_count = 0
    records = []
    for _, row in df.iterrows():
        name = str(row.get("name", "")).strip()
        if not name or name.lower() == "nan":
            continue
            
        try:
            price = float(row.get("price", 0))
        except (ValueError, TypeError):
            continue

        category = str(row.get("category", "grocery")).strip().lower()
        if category == "nan":
            category = "grocery"
            
        brand = str(row.get("brand", "")).strip()
        if brand.lower() == "nan" or not brand:
            brand = None
            
        unit = str(row.get("unit", "1 unit")).strip()
        if unit.lower() == "nan":
            unit = "1 unit"
            
        store_name = str(row.get("store_name", "Partner Hub")).strip()
        if store_name.lower() == "nan":
            store_name = "Partner Hub"
            
        is_veg = True
        veg_val = str(row.get("is_veg", "true")).lower()
        if veg_val in ("false", "0", "no", "non-veg", "nonveg"):
            is_veg = False

        row_prov_code = str(row.get("provider_code", "")).strip().lower()
        target_prov_id = prov_map.get(row_prov_code, default_prov_id)

        prod = Product(
            provider_id=target_prov_id,
            name=name,
            category=category,
            brand=brand,
            price=price,
            original_price=round(price * 1.2, 2),
            unit=unit,
            store_name=store_name,
            is_veg=is_veg
        )
        db.add(prod)
        added_count += 1
        records.append({"name": name, "price": price, "category": category})

    db.commit()
    return {
        "status": "success",
        "added_count": added_count,
        "filename": file.filename,
        "sample": records[:5]
    }


@router.delete("/products/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    p = db.get(Product, product_id)
    if not p:
        raise HTTPException(404, "Product not found")
    name = p.name
    db.delete(p)
    db.commit()
    return {"status": "deleted", "product_id": product_id, "name": name}
