import traceback

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app import store
from app.auth import router as auth_router
from app.carrier import router as carrier_router
from app.orders import router as orders_router

app = FastAPI(title="Parcel Desk")
app.include_router(auth_router)
app.include_router(orders_router)
app.include_router(carrier_router)


@app.exception_handler(Exception)
async def handle_exception(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={"error": str(exc), "trace": traceback.format_exc()},
    )


@app.on_event("startup")
def initialize_store() -> None:
    store.seed()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
