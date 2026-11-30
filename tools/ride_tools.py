import uuid
import random
from datetime import datetime, timedelta
from typing import Optional, Any
from sqlalchemy.orm import Session
from db.models import RideBooking, ServiceProvider, Address, Payment, ActivityLog

DRIVERS = [
    {"name": "Rajesh Sharma", "phone": "+91 98765 43210", "model": "Maruti WagonR (White)", "number": "MP 09 AB 1234"},
    {"name": "Sunil Verma", "phone": "+91 97555 12890", "model": "Hyundai Aura (Silver)", "number": "MP 09 CZ 8821"},
    {"name": "Amit Patel", "phone": "+91 94250 87654", "model": "Bajaj Compact Auto", "number": "MP 09 R 4590"},
    {"name": "Vikas Singh", "phone": "+91 98270 33441", "model": "Honda Activa 6G", "number": "MP 09 V 7712"},
]


def book_ride(
    db: Session,
    user_id: int,
    provider_code: str,
    ride_category: str,
    pickup_location: str,
    destination_location: str,
    estimated_fare: float
) -> RideBooking:
    provider = db.query(ServiceProvider).filter_by(code=provider_code.lower()).first()
    if not provider:
        provider = db.query(ServiceProvider).filter_by(category="ride").first()

    booking_num = f"RIDE-{provider.code[:3].upper()}-{uuid.uuid4().hex[:6].upper()}"
    driver = random.choice(DRIVERS)
    otp = str(random.randint(1000, 9999))

    ride = RideBooking(
        booking_number=booking_num,
        user_id=user_id,
        provider_id=provider.id,
        ride_category=ride_category,
        pickup_location=pickup_location,
        destination_location=destination_location,
        estimated_fare=estimated_fare,
        actual_fare=estimated_fare,
        status="CONFIRMED",
        driver_name=driver["name"],
        driver_phone=driver["phone"],
        vehicle_model=driver["model"],
        vehicle_number=driver["number"],
        otp=otp,
        estimated_arrival_mins=random.randint(3, 7),
        is_demo=True
    )
    db.add(ride)
    db.flush()

    # Record Activity Log
    act = ActivityLog(
        user_id=user_id,
        action_type="RIDE_BOOKED",
        description=f"Booked {ride_category} on {provider.name} from {pickup_location} to {destination_location}",
        metadata_json={"ride_id": ride.id, "fare": estimated_fare}
    )
    db.add(act)
    db.commit()
    db.refresh(ride)
    return ride


def get_ride(db: Session, ride_id_or_number: Any) -> Optional[RideBooking]:
    if isinstance(ride_id_or_number, int) or (isinstance(ride_id_or_number, str) and ride_id_or_number.isdigit()):
        return db.get(RideBooking, int(ride_id_or_number))
    return db.query(RideBooking).filter_by(booking_number=str(ride_id_or_number)).first()


def list_user_rides(db: Session, user_id: int, limit: int = 10) -> list[RideBooking]:
    return db.query(RideBooking).filter_by(user_id=user_id).order_by(RideBooking.created_at.desc()).limit(limit).all()


def cancel_ride(db: Session, user_id: int, ride_id: int) -> bool:
    ride = db.get(RideBooking, ride_id)
    if not ride or ride.user_id != user_id:
        return False
    if ride.status in ("COMPLETED", "CANCELLED"):
        return False

    ride.status = "CANCELLED"
    act = ActivityLog(
        user_id=user_id,
        action_type="RIDE_CANCELLED",
        description=f"Ride {ride.booking_number} cancelled",
        metadata_json={"ride_id": ride.id}
    )
    db.add(act)
    db.commit()
    return True
