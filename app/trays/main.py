import logging
from fastapi import FastAPI

from app.trays.tray_routers import router as tray_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

app = FastAPI(
    title="Product Tracking API",
    version="1.0.0",
)

app.include_router(tray_router)

@app.get("/health", tags=["meta"])
async def health():
    """Docker health check endpoint."""
    return {"status": "ok"}


