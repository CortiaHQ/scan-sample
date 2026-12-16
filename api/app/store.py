"""In-memory data for the sample application."""

users: dict[str, dict[str, str]] = {}
orders: dict[str, dict[str, str]] = {}
reset_tokens: dict[str, str] = {}


def seed() -> None:
    """Reset the store and create demo accounts."""
    from copy import deepcopy

    from app.auth import hash_password

    users.clear()
    orders.clear()
    reset_tokens.clear()

    for user_id, email, role, name in (
        ("customer-1", "alice@example.com", "customer", "Alice"),
        ("customer-2", "bob@example.com", "customer", "Bob"),
        ("staff-1", "staff@example.com", "staff", "Sam"),
    ):
        users[user_id] = {
            "id": user_id,
            "email": email,
            "password_hash": hash_password("demo-password"),
            "role": role,
            "name": name,
        }

    seeded_orders = (
        {
            "id": "order-1",
            "customer_id": "customer-1",
            "items": [
                {"sku": "BOX-RED", "name": "Red parcel box", "quantity": 1},
                {"sku": "TAPE-01", "name": "Packing tape", "quantity": 2},
            ],
            "status": "pending",
            "address": "12 Market Street, Springfield",
            "tracking_code": "TRK-100001",
            "staff_notes": "Awaiting label print.",
            "cost_price": "12.50",
        },
        {
            "id": "order-2",
            "customer_id": "customer-1",
            "items": [
                {"sku": "ENVELOPE-A4", "name": "A4 mailer", "quantity": 3},
            ],
            "status": "packed",
            "address": "12 Market Street, Springfield",
            "tracking_code": "TRK-100002",
            "staff_notes": "Ready for handoff.",
            "cost_price": "8.25",
        },
        {
            "id": "order-3",
            "customer_id": "customer-2",
            "items": [
                {"sku": "FRAGILE", "name": "Fragile sticker pack", "quantity": 1},
                {"sku": "BUBBLE", "name": "Bubble wrap", "quantity": 1},
            ],
            "status": "in_transit",
            "address": "44 River Road, Lakeside",
            "tracking_code": "TRK-200001",
            "staff_notes": "Scanned at regional hub.",
            "cost_price": "15.00",
        },
        {
            "id": "order-4",
            "customer_id": "customer-2",
            "items": [
                {"sku": "LARGE-BOX", "name": "Large shipping box", "quantity": 2},
            ],
            "status": "label_created",
            "address": "44 River Road, Lakeside",
            "tracking_code": "TRK-200002",
            "staff_notes": "Label generated, awaiting pickup.",
            "cost_price": "19.75",
        },
    )

    for order in seeded_orders:
        orders[order["id"]] = {
            "id": order["id"],
            "customer_id": order["customer_id"],
            "items": deepcopy(order["items"]),
            "status": order["status"],
            "address": order["address"],
            "tracking_code": order["tracking_code"],
            "staff_notes": order["staff_notes"],
            "cost_price": order["cost_price"],
        }
