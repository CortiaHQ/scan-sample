import React, { useState } from "react";
import axios from "axios";
import moment from "moment";

export default function App() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [token, setToken] = useState("");
  const [orderNumber, setOrderNumber] = useState("");
  const [order, setOrder] = useState(null);
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");

  async function handleSignIn(event) {
    event.preventDefault();
    if (pending) return;

    setPending(true);
    setError("");

    try {
      const credentials = { email: email.trim(), password };
      const response = await axios.post("/api/login", credentials);
      const accessToken = response.data.token || response.data.access_token;

      if (!accessToken) {
        setError("Unable to sign in. Please try again.");
        return;
      }

      setToken(accessToken);
      setPassword("");
      setEmail("");
    } catch (requestError) {
      const status = requestError.response?.status;
      setError(
        status === 401 || status === 403
          ? "The email or password is incorrect. Please try again."
          : "Unable to sign in. Check your email and password and try again."
      );
    } finally {
      setPending(false);
    }
  }

  async function handleLookup(event) {
    event.preventDefault();
    if (pending) return;

    setOrder(null);
    setError("");

    const number = orderNumber.trim();
    if (!number) {
      setError("Enter an order number.");
      return;
    }

    setPending(true);

    try {
      const response = await axios.get(
        `/api/orders/${encodeURIComponent(number)}`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      setOrder(response.data);
    } catch (requestError) {
      const status = requestError.response?.status;

      if (status === 404) {
        setError("Order not found. Check the order number and try again.");
      } else if (status === 401) {
        setToken("");
        setOrderNumber("");
        setError("Your session has expired. Please sign in again.");
      } else if (status === 403) {
        setError("You do not have permission to view this order.");
      } else {
        setError("Unable to look up your order. Please try again.");
      }
    } finally {
      setPending(false);
    }
  }

  const orderDate = order
    ? order.order_date ?? order.ordered_at ?? order.created_at
    : null;

  return (
    <main
      style={{
        maxWidth: "32rem",
        margin: "3rem auto",
        padding: "0 1.25rem",
        fontFamily: "system-ui, sans-serif",
        color: "#172b4d",
        lineHeight: 1.5,
      }}
    >
      <h1>Parcel Desk</h1>

      {!token ? (
        <form onSubmit={handleSignIn} aria-labelledby="sign-in-heading">
          <h2 id="sign-in-heading">Sign in</h2>

          <p>
            <label htmlFor="email">Email</label>
            <input
              id="email"
              name="email"
              type="email"
              autoComplete="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              required
              disabled={pending}
              style={inputStyle}
            />
          </p>

          <p>
            <label htmlFor="password">Password</label>
            <input
              id="password"
              name="password"
              type="password"
              autoComplete="current-password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              required
              disabled={pending}
              style={inputStyle}
            />
          </p>

          <button type="submit" disabled={pending} style={buttonStyle}>
            {pending ? "Signing in..." : "Sign in"}
          </button>
        </form>
      ) : (
        <form onSubmit={handleLookup} aria-labelledby="lookup-heading">
          <h2 id="lookup-heading">Look up an order</h2>

          <p>
            <label htmlFor="order-number">Order number</label>
            <input
              id="order-number"
              name="orderNumber"
              type="text"
              value={orderNumber}
              onChange={(event) => setOrderNumber(event.target.value)}
              required
              disabled={pending}
              style={inputStyle}
            />
          </p>

          <button type="submit" disabled={pending} style={buttonStyle}>
            {pending ? "Looking up order..." : "Look up order"}
          </button>
        </form>
      )}

      {error && (
        <p role="alert" style={{ color: "#b42318" }}>
          {error}
        </p>
      )}

      <div aria-live="polite">
        {order && (
          <section aria-labelledby="order-details-heading">
            <h2 id="order-details-heading">Order details</h2>
            <dl style={{ overflowWrap: "anywhere" }}>
              <dt>Status</dt>
              <dd>{order.status}</dd>

              <dt>Address</dt>
              <dd>{order.address}</dd>

              <dt>Tracking code</dt>
              <dd>{order.tracking_code}</dd>

              <dt>Order date</dt>
              <dd>
                {orderDate && moment(orderDate).isValid()
                  ? moment(orderDate).format("MM/DD/YYYY")
                  : "Not available"}
              </dd>
            </dl>
          </section>
        )}
      </div>
    </main>
  );
}

const inputStyle = {
  display: "block",
  boxSizing: "border-box",
  width: "100%",
  marginTop: "0.375rem",
  padding: "0.625rem",
  border: "1px solid #64748b",
  borderRadius: "0.375rem",
  font: "inherit",
};

const buttonStyle = {
  padding: "0.625rem 1.25rem",
  border: "none",
  borderRadius: "0.375rem",
  backgroundColor: "#174ea6",
  color: "#ffffff",
  font: "inherit",
  fontWeight: 600,
};