from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.init_db import init_db
from app.routers import auth, bookings, rooms


@asynccontextmanager
async def lifespan(
    app: FastAPI,
) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(
    title="Meeting Room Booking",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(rooms.router)
app.include_router(bookings.router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
