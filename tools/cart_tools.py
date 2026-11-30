from typing import Optional, Any
from sqlalchemy.orm import Session
from db.models import ShoppingCart, CartItem, Product, ServiceProvider, Address


def get_or_create_cart(db: Session, user_id: int, provider_id: int) -> ShoppingCart:
    cart = db.query(ShoppingCart).filter_by(user_id=user_id, provider_id=provider_id).first()
    if not cart:
        cart = ShoppingCart(user_id=user_id, provider_id=provider_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    return cart


def add_to_cart(db: Session, user_id: int, product_id: int, quantity: int = 1, instructions: Optional[str] = None) -> dict[str, Any]:
    product = db.get(Product, product_id)
    if not product:
        raise ValueError(f"Product #{product_id} not found")

    cart = get_or_create_cart(db, user_id, product.provider_id)

    item = db.query(CartItem).filter_by(cart_id=cart.id, product_id=product_id).first()
    if item:
        item.quantity += quantity
        if instructions:
            item.instructions = instructions
    else:
        item = CartItem(
            cart_id=cart.id,
            product_id=product_id,
            quantity=quantity,
            unit_price=product.price,
            instructions=instructions
        )
        db.add(item)
    db.commit()

    return get_cart_details(db, user_id)


def update_cart_quantity(db: Session, user_id: int, cart_item_id: int, quantity: int) -> dict[str, Any]:
    item = db.get(CartItem, cart_item_id)
    if not item or item.cart.user_id != user_id:
        raise ValueError("Cart item not found")

    if quantity <= 0:
        db.delete(item)
    else:
        item.quantity = quantity
    db.commit()
    return get_cart_details(db, user_id)


def remove_from_cart(db: Session, user_id: int, cart_item_id: int) -> dict[str, Any]:
    return update_cart_quantity(db, user_id, cart_item_id, 0)


def clear_cart(db: Session, user_id: int) -> dict[str, Any]:
    carts = db.query(ShoppingCart).filter_by(user_id=user_id).all()
    for c in carts:
        db.delete(c)
    db.commit()
    return {"items": [], "subtotal": 0, "total": 0, "provider": None}


def get_cart_details(db: Session, user_id: int) -> dict[str, Any]:
    cart = db.query(ShoppingCart).filter_by(user_id=user_id).first()
    if not cart or not cart.items:
        return {
            "cart_id": None,
            "provider": None,
            "items": [],
            "item_count": 0,
            "subtotal": 0.0,
            "delivery_fee": 0.0,
            "taxes": 0.0,
            "discount": 0.0,
            "total": 0.0
        }

    provider = cart.provider
    items_data = []
    subtotal = 0.0
    for it in cart.items:
        line_total = it.quantity * it.unit_price
        subtotal += line_total
        items_data.append({
            "cart_item_id": it.id,
            "product_id": it.product_id,
            "name": it.product.name,
            "brand": it.product.brand,
            "store": it.product.store_name,
            "unit": it.product.unit,
            "price": it.unit_price,
            "quantity": it.quantity,
            "line_total": line_total,
            "is_veg": it.product.is_veg,
            "instructions": it.instructions
        })

    delivery_fee = 30.0 if subtotal < 500 else 0.0
    taxes = round(subtotal * 0.05, 2)
    discount = 0.0
    total = round(subtotal + delivery_fee + taxes - discount, 2)

    return {
        "cart_id": cart.id,
        "provider": {
            "id": provider.id,
            "name": provider.name,
            "code": provider.code,
            "category": provider.category,
            "mode": provider.mode
        },
        "items": items_data,
        "item_count": sum(it["quantity"] for it in items_data),
        "subtotal": round(subtotal, 2),
        "delivery_fee": delivery_fee,
        "taxes": taxes,
        "discount": discount,
        "total": total
    }
