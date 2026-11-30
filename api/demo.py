import os
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db.session import get_db, engine
from db.models import Base, Order, RideBooking, ShoppingCart
from db.seed import seed

router = APIRouter(prefix="/api/demo", tags=["Demo"])


@router.post("/reset")
def reset_demo_db():
    """Resets the demo database to initial seeded state."""
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    seed()
    return {"success": True, "message": "Demo database successfully reset"}


@router.get("/status")
def demo_status(db: Session = Depends(get_db)):
    orders_count = db.query(Order).count()
    rides_count = db.query(RideBooking).count()
    active_cart = db.query(ShoppingCart).filter_by(user_id=1).first()
    cart_items_count = len(active_cart.items) if active_cart else 0

    return {
        "mode": "DEMO MODE",
        "demo_banner": "Simulated live integrations for Paytm Build for India AI Hackathon",
        "orders_count": orders_count,
        "rides_count": rides_count,
        "cart_items_count": cart_items_count,
        "supported_services": ["Swiggy", "Zomato", "Blinkit", "Zepto", "Instamart", "Ola", "Uber", "Rapido"],
        "sarvam_connected": bool(os.getenv("SARVAM_API_KEY"))
    }


@router.post("/simulate_step")
def simulate_step(db: Session = Depends(get_db)):
    """Advances live statuses for hackathon presentation."""
    # Advance latest order status
    latest_order = db.query(Order).order_by(Order.created_at.desc()).first()
    order_updated = None
    if latest_order:
        transitions = {
            "CONFIRMED": "PREPARING",
            "PREPARING": "OUT_FOR_DELIVERY",
            "OUT_FOR_DELIVERY": "DELIVERED"
        }
        if latest_order.status in transitions:
            latest_order.status = transitions[latest_order.status]
            order_updated = {"order_number": latest_order.order_number, "new_status": latest_order.status}

    # Advance latest ride status
    latest_ride = db.query(RideBooking).order_by(RideBooking.created_at.desc()).first()
    ride_updated = None
    if latest_ride:
        ride_transitions = {
            "CONFIRMED": "DRIVER_ARRIVING",
            "DRIVER_ARRIVING": "IN_TRIP",
            "IN_TRIP": "COMPLETED"
        }
        if latest_ride.status in ride_transitions:
            latest_ride.status = ride_transitions[latest_ride.status]
            ride_updated = {"booking_number": latest_ride.booking_number, "new_status": latest_ride.status}

    db.commit()
    return {
        "order_advanced": order_updated,
        "ride_advanced": ride_updated
    }
