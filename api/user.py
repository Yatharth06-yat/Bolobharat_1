from fastapi import APIRouter, Depends, HTTPException
from typing import Optional
from pydantic import BaseModel
from sqlalchemy.orm import Session
from db.session import get_db
from db.models import User, UserPreference, Address

router = APIRouter(prefix="/api/user", tags=["User"])


class LanguageUpdateIn(BaseModel):
    user_id: int = 1
    language: str


class PreferenceUpdateIn(BaseModel):
    user_id: int = 1
    dietary_pref: Optional[str] = None
    spice_level: Optional[str] = None
    ride_preference: Optional[str] = None


@router.get("/profile")
def get_profile(user_id: int = 1, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(404, "User not found")

    pref = user.preferences
    addresses = [{
        "id": a.id,
        "label": a.label,
        "address_line": a.address_line,
        "locality": a.locality,
        "city": a.city,
        "pincode": a.pincode,
        "is_default": a.is_default
    } for a in user.addresses]

    return {
        "id": user.id,
        "name": user.name,
        "phone": user.phone,
        "email": user.email,
        "preferred_language": user.preferred_language,
        "preferences": {
            "dietary_pref": pref.dietary_pref if pref else "all",
            "spice_level": pref.spice_level if pref else "medium",
            "ride_preference": pref.ride_preference if pref else "cheapest",
            "favorite_cuisines": pref.favorite_cuisines if pref else []
        },
        "addresses": addresses
    }


@router.post("/language")
def update_language(body: LanguageUpdateIn, db: Session = Depends(get_db)):
    user = db.get(User, body.user_id)
    if not user:
        raise HTTPException(404, "User not found")
    user.preferred_language = body.language
    db.commit()
    return {"user_id": user.id, "language": user.preferred_language}


@router.post("/preferences")
def update_preferences(body: PreferenceUpdateIn, db: Session = Depends(get_db)):
    user = db.get(User, body.user_id)
    if not user:
        raise HTTPException(404, "User not found")
    pref = user.preferences
    if not pref:
        pref = UserPreference(user_id=user.id)
        db.add(pref)

    if body.dietary_pref:
        pref.dietary_pref = body.dietary_pref
    if body.spice_level:
        pref.spice_level = body.spice_level
    if body.ride_preference:
        pref.ride_preference = body.ride_preference
    db.commit()
    return {"success": True}
