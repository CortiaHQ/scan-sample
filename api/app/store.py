"""In-memory data for the sample application."""

users: dict[str, dict[str, str]] = {}
orders: dict[str, dict[str, object]] = {}
reset_tokens: dict[str, str] = {}


def seed() -> None:
    """Reset the store and create demo accounts and orders."""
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

    for order_id, customer_id, items, address, cost_price in (
        ("order-1", "customer-1", ["Notebook"], "12 Oak Street", 8.50),
        ("order-2", "customer-1", ["Pens"], "12 Oak Street", 3.25),
        ("order-3", "customer-2", ["Parcel box"], "34 Pine Avenue", 5.00),
        ("order-4", "customer-2", ["Packing tape"], "34 Pine Avenue", 2.75),
    ):
        orders[order_id] = {
            "id": order_id,
            "customer_id": customer_id,
            "items": items,
            "status": "pending",
            "address": address,
            "tracking_code": f"TRACK-{order_id}",
            "staff_notes": "",
            "cost_price": cost_price,
        }
