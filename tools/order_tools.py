import uuid
from datetime import datetime, timedelta
from typing import Optional, Any
from sqlalchemy.orm import Session
from db.models import Order, OrderItem, Address, Payment, ActivityLog
from tools.cart_tools import get_cart_details, clear_cart


def create_order_from_cart(db: Session, user_id: int, delivery_address: Optional[str] = None, payment_method: str = "Paytm UPI") -> Order:
    cart_info = get_cart_details(db, user_id)
    if not cart_info["items"]:
        raise ValueError("Cannot checkout with an empty cart")

    if not delivery_address:
        addr = db.query(Address).filter_by(user_id=user_id, is_default=True).first()
        delivery_address = f"{addr.address_line}, {addr.locality}, {addr.city}" if addr else "Vijay Nagar, Indore"

    provider_id = cart_info["provider"]["id"]
    order_num = f"ORD-{cart_info['provider']['code'][:3].upper()}-{uuid.uuid4().hex[:6].upper()}"

    items_summary = ", ".join(f"{it['quantity']}x {it['name']}" for it in cart_info["items"])

    order = Order(
        order_number=order_num,
        user_id=user_id,
        provider_id=provider_id,
        status="CONFIRMED",
        subtotal=cart_info["subtotal"],
        delivery_fee=cart_info["delivery_fee"],
        taxes=cart_info["taxes"],
        discount=cart_info["discount"],
        total_amount=cart_info["total"],
        delivery_address=delivery_address,
        items_summary=items_summary,
        payment_method=payment_method,
        is_demo=True,
        estimated_delivery_at=datetime.now() + timedelta(minutes=25)
    )
    db.add(order)
    db.flush()

    for it in cart_info["items"]:
        order_item = OrderItem(
            order_id=order.id,
            product_id=it["product_id"],
            product_name=it["name"],
            quantity=it["quantity"],
            unit_price=it["price"],
            total_price=it["line_total"]
        )
        db.add(order_item)

    # Record Payment
    payment = Payment(
        user_id=user_id,
        order_id=order.id,
        amount=order.total_amount,
        method=payment_method,
        status="SUCCESS",
        gateway_ref=f"PAY-{uuid.uuid4().hex[:8].upper()}",
        is_demo=True
    )
    db.add(payment)

    # Activity Log
    act = ActivityLog(
        user_id=user_id,
        action_type="ORDER_PLACED",
        description=f"Order {order.order_number} placed on {cart_info['provider']['name']} for ₹{order.total_amount}",
        metadata_json={"order_id": order.id, "total": order.total_amount}
    )
    db.add(act)

    # Empty the user's cart now that order is placed
    clear_cart(db, user_id)
    db.commit()
    db.refresh(order)
    return order


def get_order(db: Session, order_id_or_number: Any) -> Optional[Order]:
    if isinstance(order_id_or_number, int) or (isinstance(order_id_or_number, str) and order_id_or_number.isdigit()):
        return db.get(Order, int(order_id_or_number))
    return db.query(Order).filter_by(order_number=str(order_id_or_number)).first()


def list_user_orders(db: Session, user_id: int, limit: int = 10) -> list[Order]:
    return db.query(Order).filter_by(user_id=user_id).order_by(Order.created_at.desc()).limit(limit).all()


def cancel_order(db: Session, user_id: int, order_id: int) -> bool:
    order = db.get(Order, order_id)
    if not order or order.user_id != user_id:
        return False
    if order.status in ("DELIVERED", "CANCELLED"):
        return False

    order.status = "CANCELLED"
    act = ActivityLog(
        user_id=user_id,
        action_type="ORDER_CANCELLED",
        description=f"Order {order.order_number} cancelled",
        metadata_json={"order_id": order.id}
    )
    db.add(act)
    db.commit()
    return True
