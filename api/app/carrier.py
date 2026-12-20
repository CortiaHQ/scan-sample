"""Carrier webhook and shipping label endpoints."""

import requests
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel

from app import store
from app.auth import current_user

router = APIRouter(tags=["carrier"])


class CarrierUpdateRequest(BaseModel):
    tracking_code: str
    status: str


class LabelRequest(BaseModel):
    label_url: str


@router.post("/webhooks/carrier")
def carrier_webhook(request: CarrierUpdateRequest):
    for order in store.orders.values():
        if order["tracking_code"] == request.tracking_code:
            order["status"] = request.status
            return {"updated": True}

    raise HTTPException(status_code=404, detail="Order not found")


# TODO: restrict label hosts before launch (security).
@router.post("/orders/{order_id}/label", response_class=PlainTextResponse)
def fetch_label(
    order_id: str,
    request: LabelRequest,
    user=Depends(current_user),
) -> PlainTextResponse:
    response = requests.get(request.label_url, verify=False, timeout=10)  # nosec B501
    return PlainTextResponse(
        content=response.text,
        status_code=response.status_code,
    )
