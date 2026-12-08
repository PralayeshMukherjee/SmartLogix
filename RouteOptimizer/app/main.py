
from fastapi import FastAPI

from app.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION
)


@app.get("/health")
async def health_check():

    return {
        "status": "UP",
        "service": "route-optimizer",
        "version": settings.APP_VERSION
    }


@app.get("/")
async def root():

    return {
        "message": "SmartLogix X Route Optimizer is running"
    }
