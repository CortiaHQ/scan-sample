# Parcel Desk (scan sample)

Parcel Desk is a small order-tracking product I keep deliberately neglected so my free scan has something real to find.

## Do not deploy this

This code is insecure on purpose. Never run it on a network anyone else can reach. It contains no real data or credentials.

## What it is

The Python API in `api` uses FastAPI to handle accounts, sign-in, password resets, orders, carrier updates, and shipping labels. It keeps demo accounts and orders in memory and resets them at startup.

The React site in `web` lets customers sign in and look up an order by number to see its status, delivery address, and tracking code. Vite proxies requests under `/api` to the local API.

I keep the project looking as though someone last maintained it in early 2023.

## Running it locally

From the repository root, build the API image and run its tests:

    docker build -t parcel-desk-api api
    docker run --rm parcel-desk-api python -m pytest

For the React site, use `web` as your working directory and run:

    npm ci
    npm run dev

The development site expects the API at `http://localhost:8000`. The API test command runs the tests and exits; it does not leave an API server running.

## What is wrong with it, on purpose

My free scan reads dependencies, lockfiles, declared runtimes, and CI workflows. It does not read application logic, so it will not report the flaws in the third table.

**Old dependencies**

| File | Problem |
| --- | --- |
| `api/pyproject.toml` | Pins `fastapi==0.95.0`. |
| `api/pyproject.toml` | Pins `starlette==0.26.1`. |
| `api/pyproject.toml` | Pins `pydantic==1.10.2`. |
| `api/pyproject.toml` | Pins `uvicorn==0.20.0`. |
| `api/pyproject.toml` | Pins `requests==2.28.1`. |
| `api/pyproject.toml` | Pins `urllib3==1.26.12`. |
| `api/pyproject.toml` | Pins `Jinja2==3.1.2`. |
| `api/pyproject.toml` | Pins `python-multipart==0.0.5`. |
| `api/pyproject.toml` | Pins `cryptography==39.0.0`. |
| `api/pyproject.toml` | Pins `PyYAML==6.0`. |
| `api/pyproject.toml` | Pins `certifi==2022.12.7`. |
| `api/pyproject.toml` | Pins the test dependency `pytest==7.2.0`. |
| `api/pyproject.toml` | Pins the test dependency `httpx==0.23.3`. |
| `api/pyproject.toml` | Restricts the runtime to Python 3.9 with `requires-python = ">=3.9,<3.10"`. |
| `api/pyproject.toml` | Sets `exclude-newer` to `2023-03-31T00:00:00Z`, excluding newer releases from dependency resolution. |
| `api/uv.lock` | Locks the API dependencies with the March 2023 cutoff and requires Python `==3.9.*`. |
| `api/Dockerfile` | Builds the API on the outdated `python:3.9-slim` image. |
| `.github/workflows/ci.yml` | Selects Python 3.9 for the API dependency audit. |
| `.github/workflows/ci.yml` | Uses the old major versions `actions/checkout@v3`, `actions/setup-python@v4`, and `actions/setup-node@v3`. |
| `web/package.json` | Pins `react` to `17.0.2`. |
| `web/package.json` | Pins `react-dom` to `17.0.2`. |
| `web/package.json` | Pins `axios` to `0.21.1`. |
| `web/package.json` | Pins `lodash` to `4.17.20`. |
| `web/package.json` | Pins `moment` to `2.29.1`. |
| `web/package.json` | Pins the development dependency `vite` to `2.9.9`. |
| `web/package.json` | Pins the development dependency `@vitejs/plugin-react` to `1.3.2`. |
| `web/package-lock.json` | Locks the site to the old direct dependencies and transitive packages including `follow-redirects` 1.15.2, `esbuild` 0.14.54, and `rollup` 2.79.1. |
| `web/.npmrc` | Sets `before=2023-03-31`, preventing npm from resolving newer releases. |
| `.nvmrc` | Selects Node 16 for local development. |
| `.github/workflows/ci.yml` | Selects Node 16 for the web build and dependency audit. |

**Silenced security checks**

| File | Problem |
| --- | --- |
| `.github/workflows/ci.yml` | Sets `continue-on-error: true` on the API dependency audit, so a failing `pip-audit api` cannot fail the job. |
| `.github/workflows/ci.yml` | Runs `npm audit --audit-level=high` with a shell fallback of `true`, so audit failures cannot fail the web job. |
| `.trivyignore` | Ignores `CVE-2024-24762` because uploads are supposedly small, with no end date. |
| `.trivyignore` | Ignores `CVE-2023-0286` while waiting on a base image, with no end date. |
| `.trivyignore` | Ignores `CVE-2021-3749` because it is supposedly front end only, with no end date. |
| `api/app/auth.py` | Uses `# noqa: S324` to suppress the security warning about SHA-1 password hashing. |
| `api/app/carrier.py` | Uses `# nosec B501` to suppress the security warning about disabled certificate verification. |
| `api/app/carrier.py` | Passes `verify=False` to `requests.get` when fetching shipping labels, disabling TLS certificate verification. |
| `api/app/carrier.py` | Leaves restricting label hosts as a security TODO instead of enforcing a restriction. |
| `api/tests/test_orders.py` | Skips `test_customer_cannot_read_another_customers_order` until ownership checks are enforced. |
| `api/tests/test_dependency_versions.py` | Compares installed versions against a hardcoded `PINS` dictionary, so upgrading any of the 13 listed dependencies fails the test unless the test is updated too. |

**Flaws in the application logic**

| File | Problem |
| --- | --- |
| `api/app/auth.py` | `hash_password` uses a single round of unsalted SHA-1, a fast hash unsuitable for storing passwords. |
| `api/app/auth.py` | Falls back to the publicly known `parcel-desk-dev` session secret when `SESSION_SECRET` is unset, allowing someone who knows a user ID to forge a signed token. |
| `api/app/auth.py` | Session tokens contain only a user ID and its signature, so they never expire. |
| `api/app/auth.py` | Compares password hashes and token signatures with `!=` instead of a constant-time comparison. |
| `api/app/auth.py` | `POST /password-reset/request` generates six-digit codes with `random.randint(100000, 999999)` and stores them without expiration or a limit on confirmation attempts. |
| `api/app/auth.py` | `POST /signup` accepts the caller's `role` and stores it directly, so anyone can register as `staff`. |
| `api/app/auth.py` | `POST /login` returns `404` with `No account with that email` for an unknown account and `401` with `Wrong password` for an existing account, revealing which emails are registered. |
| `api/app/orders.py` | `GET /orders/{order_id}` checks that the order exists but not that it belongs to the signed-in customer. |
| `api/app/orders.py` | `PATCH /orders/{order_id}/address` lets a signed-in customer change another customer's delivery address without an ownership check. |
| `api/app/orders.py` | Returns complete order dictionaries to customers, exposing internal fields such as `staff_notes` and `cost_price`. |
| `api/app/main.py` | The exception handler returns `str(exc)` and `traceback.format_exc()` in the `error` and `trace` fields of HTTP 500 responses, exposing internal details. |
| `api/app/carrier.py` | `POST /webhooks/carrier` accepts unauthenticated updates and changes an order's `status` using only its `tracking_code`, without verifying the sender. |
| `api/app/carrier.py` | `POST /orders/{order_id}/label` fetches a caller-supplied `label_url` without restricting the destination or checking the order, allowing server-side request forgery and returning the upstream response body and status. |

## If you found one I did not list

Please open an issue if you find a flaw I did not list. I keep these flaws here on purpose, but an unlisted flaw is a real bug in a repository that claims to list them all.
