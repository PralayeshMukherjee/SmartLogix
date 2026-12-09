from fastapi import FastAPI

from app.config import settings
from app.api.osrm_routes import router as osrm_router


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION
)


app.include_router(osrm_router)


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
