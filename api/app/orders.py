from fastapi import APIRouter, Body, Depends, HTTPException

from .auth import current_user
from .store import ORDERS

router = APIRouter(prefix="/orders")


def get_order_or_404(order_id: str) -> dict:
    order = ORDERS.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.get("")
def list_orders(user: dict = Depends(current_user)):
    return [
        order
        for order in ORDERS.values()
        if order["customer_id"] == user["id"]
    ]


@router.get("/{order_id}")
def get_order(order_id: str, user: dict = Depends(current_user)):
    return get_order_or_404(order_id)


@router.patch("/{order_id}/address")
def update_address(
    order_id: str,
    address: str = Body(..., embed=True),
    user: dict = Depends(current_user),
):
    order = get_order_or_404(order_id)
    order["address"] = address
    return order


@router.patch("/{order_id}/status")
def update_status(
    order_id: str,
    status: str = Body(..., embed=True),
    user: dict = Depends(current_user),
):
    if user.get("role") != "staff":
        raise HTTPException(status_code=403, detail="Staff access required")
    order = get_order_or_404(order_id)
    order["status"] = status
    return order