from fastapi import FastAPI

from app.trays.test_routes import router as test_router

app = FastAPI(title="Practicing API")

app.include_router(test_router)


