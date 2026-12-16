from fastapi import APIRouter, Body, Depends, HTTPException

from . import store
from .auth import current_user

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("")
def list_orders(user=Depends(current_user)):
    return [
        order
        for order in store.orders.values()
        if order["customer_id"] == user["customer_id"]
    ]


@router.get("/{order_id}")
def get_order(order_id: str, user=Depends(current_user)):
    order = store.orders.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.patch("/{order_id}/address")
def update_address(
    order_id: str, body: dict = Body(...), user=Depends(current_user)
):
    order = store.orders.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    order["address"] = body["address"]
    return order


@router.patch("/{order_id}/status")
def update_status(
    order_id: str, body: dict = Body(...), user=Depends(current_user)
):
    if user["role"] != "staff":
        raise HTTPException(status_code=403, detail="Staff access required")
    order = store.orders.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    order["status"] = body["status"]
    return order