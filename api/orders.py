from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from db.session import get_db
from tools.order_tools import create_order_from_cart, get_order, list_user_orders, cancel_order

router = APIRouter(prefix="/api/orders", tags=["Orders"])


class CheckoutIn(BaseModel):
    user_id: int = 1
    delivery_address: Optional[str] = None
    payment_method: str = "Paytm UPI"


@router.get("")
def get_orders(user_id: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    orders = list_user_orders(db, user_id, limit)
    return [{
        "id": o.id,
        "order_number": o.order_number,
        "provider": o.provider.name,
        "provider_code": o.provider.code,
        "status": o.status,
        "subtotal": o.subtotal,
        "delivery_fee": o.delivery_fee,
        "taxes": o.taxes,
        "discount": o.discount,
        "total_amount": o.total_amount,
        "delivery_address": o.delivery_address,
        "items_summary": o.items_summary,
        "payment_method": o.payment_method,
        "is_demo": o.is_demo,
        "created_at": o.created_at.isoformat(),
        "estimated_delivery_at": o.estimated_delivery_at.isoformat() if o.estimated_delivery_at else None,
        "items": [{
            "id": it.id,
            "product_name": it.product_name,
            "quantity": it.quantity,
            "unit_price": it.unit_price,
            "total_price": it.total_price
        } for it in o.items]
    } for o in orders]


@router.post("/checkout")
def checkout(body: CheckoutIn, db: Session = Depends(get_db)):
    try:
        order = create_order_from_cart(db, body.user_id, body.delivery_address, body.payment_method)
        return {
            "success": True,
            "order_id": order.id,
            "order_number": order.order_number,
            "provider": order.provider.name,
            "total_amount": order.total_amount,
            "status": order.status,
            "estimated_delivery_at": order.estimated_delivery_at.isoformat() if order.estimated_delivery_at else None,
            "is_demo": order.is_demo
        }
    except Exception as e:
        raise HTTPException(400, str(e))


@router.get("/{order_id}")
def get_order_details(order_id: int, db: Session = Depends(get_db)):
    order = get_order(db, order_id)
    if not order:
        raise HTTPException(404, "Order not found")
    return {
        "id": order.id,
        "order_number": order.order_number,
        "provider": order.provider.name,
        "provider_code": order.provider.code,
        "status": order.status,
        "subtotal": order.subtotal,
        "delivery_fee": order.delivery_fee,
        "taxes": order.taxes,
        "total_amount": order.total_amount,
        "delivery_address": order.delivery_address,
        "items_summary": order.items_summary,
        "is_demo": order.is_demo,
        "items": [{
            "id": it.id,
            "product_name": it.product_name,
            "quantity": it.quantity,
            "unit_price": it.unit_price,
            "total_price": it.total_price
        } for it in order.items]
    }


@router.post("/{order_id}/cancel")
def cancel_order_api(order_id: int, user_id: int = 1, db: Session = Depends(get_db)):
    ok = cancel_order(db, user_id, order_id)
    if not ok:
        raise HTTPException(400, "Unable to cancel order (already delivered or cancelled)")
    return {"success": True, "message": "Order cancelled successfully"}
