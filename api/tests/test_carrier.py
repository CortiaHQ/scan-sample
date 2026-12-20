"""Integration tests for carrier webhooks and shipping labels."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app import store
from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_headers(client):
    response = client.post(
        "/login",
        json={
            "email": "alice@example.com",
            "password": "demo-password",
        },
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['token']}"}


def test_carrier_update_changes_matching_order_status(client):
    order = store.orders["order-1"]
    original_statuses = {
        order_id: item["status"]
        for order_id, item in store.orders.items()
    }

    response = client.post(
        "/webhooks/carrier",
        json={
            "tracking_code": order["tracking_code"],
            "status": "delivered",
        },
    )

    assert response.status_code == 200
    assert store.orders["order-1"]["status"] == "delivered"

    for order_id, status in original_statuses.items():
        if order_id != "order-1":
            assert store.orders[order_id]["status"] == status


def test_carrier_update_unknown_tracking_code_returns_404(client):
    original_statuses = {
        order_id: order["status"]
        for order_id, order in store.orders.items()
    }

    response = client.post(
        "/webhooks/carrier",
        json={
            "tracking_code": "UNKNOWN-TRACKING-CODE",
            "status": "delivered",
        },
    )

    assert response.status_code == 404
    assert {
        order_id: order["status"]
        for order_id, order in store.orders.items()
    } == original_statuses


def test_label_fetch_returns_upstream_body_and_status(
    client, auth_headers, monkeypatch
):
    label_url = "https://carrier.example.com/labels/order-1"
    fake_get = Mock(
        return_value=SimpleNamespace(
            text="Shipping label for order-1",
            status_code=202,
        )
    )
    monkeypatch.setattr("app.carrier.requests.get", fake_get)

    response = client.post(
        "/orders/order-1/label",
        json={"label_url": label_url},
        headers=auth_headers,
    )

    fake_get.assert_called_once_with(label_url, verify=False, timeout=10)
    assert response.status_code == 202
    assert response.text == "Shipping label for order-1"
    assert response.headers["content-type"].startswith("text/plain")


def test_label_fetch_requires_authentication(client, monkeypatch):
    fake_get = Mock()
    monkeypatch.setattr("app.carrier.requests.get", fake_get)

    response = client.post(
        "/orders/order-1/label",
        json={"label_url": "https://carrier.example.com/labels/order-1"},
    )

    assert response.status_code == 401
    fake_get.assert_not_called()


@pytest.mark.parametrize(
    "path",
    ["/webhooks/carrier", "/orders/{order_id}/label"],
)
def test_carrier_routes_registered_exactly_once(path):
    matching_routes = [
        route
        for route in app.routes
        if route.path == path and "POST" in getattr(route, "methods", set())
    ]

    assert len(matching_routes) == 1
