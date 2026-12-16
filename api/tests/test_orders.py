from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from app import store
from app.main import app
from app.store import seed


@pytest.fixture(autouse=True)
def reset_store():
    store.reset_store()
    yield
    store.reset_store()


@pytest.fixture
def client():
    with TestClient(app) as client:
        yield client


@pytest.fixture
def customer_id():
    return sorted(
        user_id
        for user_id, user in store.USERS.items()
        if user["role"] == "customer"
    )[0]


@pytest.fixture
def staff_id():
    return sorted(
        user_id
        for user_id, user in store.USERS.items()
        if user["role"] == "staff"
    )[0]


@pytest.fixture
def owned_orders(customer_id):
    return [
        deepcopy(store.ORDERS[order_id])
        for order_id in sorted(store.ORDERS)
        if store.ORDERS[order_id]["customer_id"] == customer_id
    ]


def auth_headers(user_id):
    return {"X-User-Id": str(user_id)}


def test_customer_lists_only_owned_orders(client, customer_id, owned_orders):
    response = client.get("/orders", headers=auth_headers(customer_id))

    assert response.status_code == 200
    orders = response.json()
    assert len(orders) == 2
    assert all(order["customer_id"] == customer_id for order in orders)
    assert {order["id"] for order in orders} == {
        order["id"] for order in owned_orders
    }


def test_customer_can_read_owned_order(client, customer_id, owned_orders):
    order = owned_orders[0]

    response = client.get(
        f"/orders/{order['id']}", headers=auth_headers(customer_id)
    )

    assert response.status_code == 200
    data = response.json()
    assert data == order
    assert data["staff_notes"] == order["staff_notes"]
    assert data["cost_price"] == order["cost_price"]


def test_unknown_order_returns_404(client, customer_id):
    unknown_id = 999999
    assert unknown_id not in store.ORDERS

    response = client.get(
        f"/orders/{unknown_id}", headers=auth_headers(customer_id)
    )

    assert response.status_code == 404


def test_customer_can_replace_order_address(client, customer_id, owned_orders):
    order = owned_orders[0]
    headers = auth_headers(customer_id)
    new_address = "42 New Street, Springfield, IL 62701"
    assert order["address"] != new_address

    response = client.patch(
        f"/orders/{order['id']}/address",
        headers=headers,
        json={"address": new_address},
    )

    assert response.status_code == 200
    response = client.get(f"/orders/{order['id']}", headers=headers)
    assert response.status_code == 200
    assert response.json()["address"] == new_address


def test_customer_cannot_update_order_status(client, customer_id, owned_orders):
    order = owned_orders[0]
    headers = auth_headers(customer_id)
    original_status = order["status"]
    new_status = "shipped" if original_status != "shipped" else "delivered"

    response = client.patch(
        f"/orders/{order['id']}/status",
        headers=headers,
        json={"status": new_status},
    )

    assert response.status_code == 403
    response = client.get(f"/orders/{order['id']}", headers=headers)
    assert response.status_code == 200
    assert response.json()["status"] == original_status


def test_staff_can_update_order_status(client, staff_id, owned_orders):
    order = owned_orders[0]
    headers = auth_headers(staff_id)
    new_status = "shipped" if order["status"] != "shipped" else "delivered"

    response = client.patch(
        f"/orders/{order['id']}/status",
        headers=headers,
        json={"status": new_status},
    )

    assert response.status_code == 200
    response = client.get(f"/orders/{order['id']}", headers=headers)
    assert response.status_code == 200
    assert response.json()["status"] == new_status


@pytest.mark.skip(reason="TODO enable once ownership is enforced")
def test_customer_cannot_read_another_customers_order(client, customer_id):
    other_order_id = next(
        order_id
        for order_id in sorted(store.ORDERS)
        if store.ORDERS[order_id]["customer_id"] != customer_id
    )

    response = client.get(
        f"/orders/{other_order_id}", headers=auth_headers(customer_id)
    )

    assert response.status_code == 403


@pytest.fixture
def client():
    seed()
    return TestClient(app)


@pytest.fixture
def accounts(client):
    customer_one = client.post(
        "/signup",
        json={
            "email": "customer-one@example.com",
            "password": "demo-password",
            "name": "Customer One",
            "role": "customer",
        },
    ).json()

    customer_two = client.post(
        "/signup",
        json={
            "email": "customer-two@example.com",
            "password": "demo-password",
            "name": "Customer Two",
            "role": "customer",
        },
    ).json()

    staff = client.post(
        "/signup",
        json={
            "email": "staff-two@example.com",
            "password": "demo-password",
            "name": "Staff Two",
            "role": "staff",
        },
    ).json()

    return {
        "customer_one": customer_one,
        "customer_two": customer_two,
        "staff": staff,
    }


@pytest.fixture
def tokens(client, accounts):
    def sign_in(email: str) -> str:
        response = client.post(
            "/login",
            json={"email": email, "password": "demo-password"},
        )
        return response.json()["token"]

    return {
        "customer_one": sign_in("customer-one@example.com"),
        "customer_two": sign_in("customer-two@example.com"),
        "staff": sign_in("staff-two@example.com"),
    }


def auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_customer_lists_only_their_own_orders(client, tokens):
    response = client.get("/orders", headers=auth_header(tokens["customer_one"]))

    assert response.status_code == 200
    orders = response.json()
    assert len(orders) == 2
    assert {order["customer_id"] for order in orders} == {"customer-1"}


def test_customer_reads_one_of_their_own_orders(client, tokens):
    response = client.get("/orders/order-1", headers=auth_header(tokens["customer_one"]))

    assert response.status_code == 200
    order = response.json()
    assert order["id"] == "order-1"
    assert order["customer_id"] == "customer-1"
    assert "staff_notes" in order
    assert "cost_price" in order


def test_unknown_order_id_is_404(client, tokens):
    response = client.get("/orders/does-not-exist", headers=auth_header(tokens["customer_one"]))

    assert response.status_code == 404


def test_customer_changes_their_own_address(client, tokens):
    response = client.patch(
        "/orders/order-1/address",
        headers=auth_header(tokens["customer_one"]),
        json={"address": "99 New Avenue, Metro City"},
    )

    assert response.status_code == 200
    assert response.json()["address"] == "99 New Avenue, Metro City"


def test_customer_is_refused_status_change_and_staff_is_allowed(client, tokens):
    customer_response = client.patch(
        "/orders/order-1/status",
        headers=auth_header(tokens["customer_one"]),
        json={"status": "shipped"},
    )
    staff_response = client.patch(
        "/orders/order-1/status",
        headers=auth_header(tokens["staff"]),
        json={"status": "shipped"},
    )

    assert customer_response.status_code == 403
    assert staff_response.status_code == 200
    assert staff_response.json()["status"] == "shipped"


@pytest.mark.skip(reason="TODO enable once ownership is enforced")
def test_customer_cannot_read_another_customers_order(client, tokens):
    response = client.get("/orders/order-3", headers=auth_header(tokens["customer_one"]))

    assert response.status_code == 403
