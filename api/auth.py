from fastapi import APIRouter, Depends, HTTPException
from typing import Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session
from db.session import get_db
from db.models import User, UserPreference, Address

router = APIRouter(prefix="/api/auth", tags=["Auth"])


class LoginIn(BaseModel):
    username_or_email: str
    password: str


class RegisterIn(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    password: str
    preferred_language: str = "hi-IN"
    current_location_name: Optional[str] = "Vijay Nagar, Indore"


class LocationUpdateIn(BaseModel):
    user_id: int
    lat: float
    lng: float
    location_name: Optional[str] = None


@router.post("/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    identifier = body.username_or_email.strip().lower()
    user = db.query(User).filter(
        (User.email.ilike(identifier)) | (User.name.ilike(identifier))
    ).first()
    
    if not user:
        raise HTTPException(401, "No account found with this email/name")
        
    # Check demo password
    if user.password_hash and user.password_hash != body.password:
        raise HTTPException(401, "Incorrect password")

    return {
        "status": "success",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "phone": user.phone,
            "role": user.role,
            "preferred_language": user.preferred_language,
            "current_location_name": user.current_location_name or "Vijay Nagar, Indore",
            "current_lat": user.current_lat,
            "current_lng": user.current_lng
        }
    }


@router.post("/register")
def register(body: RegisterIn, db: Session = Depends(get_db)):
    email = body.email.strip().lower()
    existing = db.query(User).filter(User.email.ilike(email)).first()
    if existing:
        raise HTTPException(400, "An account with this email already exists")

    new_user = User(
        name=body.name.strip(),
        email=email,
        phone=body.phone.strip() if body.phone else None,
        password_hash=body.password,
        role="user",
        preferred_language=body.preferred_language,
        current_location_name=body.current_location_name or "Vijay Nagar, Indore",
        current_lat=22.7533,
        current_lng=75.8937
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Add default address
    addr = Address(
        user_id=new_user.id,
        label="Home",
        address_line=new_user.current_location_name or "Vijay Nagar, Indore",
        locality="Vijay Nagar",
        city="Indore",
        is_default=True,
        lat=22.7533,
        lng=75.8937
    )
    db.add(addr)
    db.commit()

    return {
        "status": "success",
        "user": {
            "id": new_user.id,
            "name": new_user.name,
            "email": new_user.email,
            "phone": new_user.phone,
            "role": new_user.role,
            "preferred_language": new_user.preferred_language,
            "current_location_name": new_user.current_location_name
        }
    }


@router.post("/location")
def update_user_location(body: LocationUpdateIn, db: Session = Depends(get_db)):
    user = db.get(User, body.user_id)
    if not user:
        raise HTTPException(404, "User not found")
        
    user.current_lat = body.lat
    user.current_lng = body.lng
    if body.location_name:
        user.current_location_name = body.location_name
    else:
        user.current_location_name = f"Live GPS ({round(body.lat, 4)}, {round(body.lng, 4)})"
        
    db.commit()
    return {
        "status": "success",
        "user_id": user.id,
        "current_location_name": user.current_location_name,
        "lat": user.current_lat,
        "lng": user.current_lng
    }


@router.get("/users")
def list_all_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return [{
        "id": u.id,
        "name": u.name,
        "email": u.email,
        "role": u.role,
        "preferred_language": u.preferred_language,
        "current_location_name": u.current_location_name
    } for u in users]
