from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from db.session import get_db
from integrations.manager import integration_manager
from tools.ride_tools import book_ride, get_ride, list_user_rides, cancel_ride

router = APIRouter(prefix="/api/rides", tags=["Rides"])


class BookRideIn(BaseModel):
    user_id: int = 1
    provider_code: str
    ride_category: str
    pickup_location: str
    destination_location: str
    estimated_fare: float


@router.get("")
def get_rides(user_id: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    rides = list_user_rides(db, user_id, limit)
    return [{
        "id": r.id,
        "booking_number": r.booking_number,
        "provider": r.provider.name,
        "provider_code": r.provider.code,
        "ride_category": r.ride_category,
        "pickup": r.pickup_location,
        "destination": r.destination_location,
        "fare": r.estimated_fare,
        "status": r.status,
        "driver_name": r.driver_name,
        "driver_phone": r.driver_phone,
        "vehicle": f"{r.vehicle_model} ({r.vehicle_number})",
        "otp": r.otp,
        "eta_mins": r.estimated_arrival_mins,
        "is_demo": r.is_demo,
        "created_at": r.created_at.isoformat()
    } for r in rides]


@router.get("/estimates")
def get_estimates(pickup: str = Query(...), destination: str = Query(...)):
    estimates = integration_manager.get_ride_estimates(pickup, destination)
    return [e.__dict__ for e in estimates]


@router.post("/book")
def book(body: BookRideIn, db: Session = Depends(get_db)):
    try:
        ride = book_ride(
            db, body.user_id,
            body.provider_code,
            body.ride_category,
            body.pickup_location,
            body.destination_location,
            body.estimated_fare
        )
        return {
            "success": True,
            "booking_id": ride.id,
            "booking_number": ride.booking_number,
            "provider": ride.provider.name,
            "driver": ride.driver_name,
            "driver_phone": ride.driver_phone,
            "vehicle": f"{ride.vehicle_model} ({ride.vehicle_number})",
            "otp": ride.otp,
            "eta_mins": ride.estimated_arrival_mins,
            "status": ride.status,
            "is_demo": ride.is_demo
        }
    except Exception as e:
        raise HTTPException(400, str(e))


@router.get("/{ride_id}")
def get_ride_info(ride_id: int, db: Session = Depends(get_db)):
    ride = get_ride(db, ride_id)
    if not ride:
        raise HTTPException(404, "Ride not found")
    return {
        "id": ride.id,
        "booking_number": ride.booking_number,
        "provider": ride.provider.name,
        "ride_category": ride.ride_category,
        "pickup": ride.pickup_location,
        "destination": ride.destination_location,
        "fare": ride.estimated_fare,
        "status": ride.status,
        "driver_name": ride.driver_name,
        "driver_phone": ride.driver_phone,
        "vehicle": f"{ride.vehicle_model} ({ride.vehicle_number})",
        "otp": ride.otp,
        "eta_mins": ride.estimated_arrival_mins,
        "is_demo": ride.is_demo
    }


@router.post("/{ride_id}/cancel")
def cancel_ride_api(ride_id: int, user_id: int = 1, db: Session = Depends(get_db)):
    ok = cancel_ride(db, user_id, ride_id)
    if not ok:
        raise HTTPException(400, "Unable to cancel ride")
    return {"success": True, "message": "Ride cancelled successfully"}
