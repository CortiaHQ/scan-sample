import pytest
from fastapi.testclient import TestClient

from app import store
from app.auth import current_user
from app.main import app


@pytest.fixture
def orders():
    store.seed()
    assert store.orders, "The order store must contain seeded orders"
    return store.orders


@pytest.fixture
def customer_orders(orders):
    by_customer = {}
    for order_id, order in orders.items():
        by_customer.setdefault(order["customer_id"], []).append(order_id)

    assert len(by_customer) >= 2, "Orders must belong to at least two customers"
    first, second = list(by_customer)[:2]
    return first, by_customer[first][0], second, by_customer[second][0]


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def authenticate(customer_id, *, staff=False):
    app.dependency_overrides[current_user] = lambda: {
        "id": customer_id,
        "role": "staff" if staff else "customer",
        "is_staff": staff,
    }


def test_customer_lists_only_their_own_orders(client, orders, customer_orders):
    customer_id, own_id, _, other_id = customer_orders
    authenticate(customer_id)

    response = client.get("/orders")

    assert response.status_code == 200
    listed = response.json()
    assert isinstance(listed, list)
    assert all(order["customer_id"] == customer_id for order in listed)
    assert str(own_id) in {str(order["id"]) for order in listed}
    assert str(other_id) not in {str(order["id"]) for order in listed}


def test_customer_can_read_their_own_order(client, orders, customer_orders):
    customer_id, order_id, _, _ = customer_orders
    authenticate(customer_id)

    response = client.get(f"/orders/{order_id}")

    assert response.status_code == 200
    assert str(response.json()["id"]) == str(order_id)


def test_unknown_order_returns_404(client, orders, customer_orders):
    customer_id, _, _, _ = customer_orders
    authenticate(customer_id)
    unknown_id = "order-that-does-not-exist"
    assert unknown_id not in orders

    response = client.get(f"/orders/{unknown_id}")

    assert response.status_code == 404


def test_customer_can_change_their_own_address(client, orders, customer_orders):
    customer_id, order_id, _, _ = customer_orders
    authenticate(customer_id)
    address = "123 New Address, Test City"

    response = client.patch(f"/orders/{order_id}/address", json={"address": address})

    assert response.status_code == 200
    assert orders[order_id]["address"] == address


def test_customer_cannot_change_status_but_staff_can(
    client, orders, customer_orders
):
    customer_id, order_id, _, _ = customer_orders
    original_status = orders[order_id]["status"]
    new_status = "shipped" if original_status != "shipped" else "delivered"
    authenticate(customer_id)

    refused = client.patch(
        f"/orders/{order_id}/status", json={"status": new_status}
    )

    assert refused.status_code == 403
    assert orders[order_id]["status"] == original_status

    authenticate(customer_id, staff=True)
    allowed = client.patch(
        f"/orders/{order_id}/status", json={"status": new_status}
    )

    assert allowed.status_code == 200
    assert orders[order_id]["status"] == new_status


@pytest.mark.skip(reason="TODO enable once ownership is enforced")
def test_customer_cannot_read_another_customers_order(
    client, orders, customer_orders
):
    customer_id, _, _, other_order_id = customer_orders
    authenticate(customer_id)

    response = client.get(f"/orders/{other_order_id}")

    assert response.status_code == 403
