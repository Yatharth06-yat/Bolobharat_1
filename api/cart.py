from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from db.session import get_db
from tools.cart_tools import add_to_cart, update_cart_quantity, remove_from_cart, clear_cart, get_cart_details

router = APIRouter(prefix="/api/cart", tags=["Cart"])


class CartAddIn(BaseModel):
    user_id: int = 1
    product_id: int
    quantity: int = 1
    instructions: Optional[str] = None


class CartUpdateIn(BaseModel):
    user_id: int = 1
    cart_item_id: int
    quantity: int


@router.get("")
def get_cart(user_id: int = 1, db: Session = Depends(get_db)):
    return get_cart_details(db, user_id)


@router.post("/add")
def api_add_to_cart(body: CartAddIn, db: Session = Depends(get_db)):
    try:
        return add_to_cart(db, body.user_id, body.product_id, body.quantity, body.instructions)
    except Exception as e:
        raise HTTPException(400, str(e))


@router.post("/update")
def api_update_cart(body: CartUpdateIn, db: Session = Depends(get_db)):
    try:
        return update_cart_quantity(db, body.user_id, body.cart_item_id, body.quantity)
    except Exception as e:
        raise HTTPException(400, str(e))


@router.delete("/remove/{item_id}")
def api_remove_cart(item_id: int, user_id: int = 1, db: Session = Depends(get_db)):
    try:
        return remove_from_cart(db, user_id, item_id)
    except Exception as e:
        raise HTTPException(400, str(e))


@router.post("/clear")
def api_clear_cart(user_id: int = 1, db: Session = Depends(get_db)):
    return clear_cart(db, user_id)
