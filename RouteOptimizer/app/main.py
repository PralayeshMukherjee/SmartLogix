from fastapi import FastAPI

from app.config import settings
from app.api.osrm_routes import router as osrm_router
from app.api.optimization_routes import router as optimization_router
from app.api.dynamic_routes import router as dynamic_router
from app.api.cvrp_routes import router as cvrp_router
from app.api.vrptw_routes import router as vrptw_router
from app.api.pdp_routes import router as pdp_router


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION
)


app.include_router(osrm_router)
app.include_router(optimization_router)
app.include_router(dynamic_router)
app.include_router(cvrp_router)
app.include_router(vrptw_router)
app.include_router(pdp_router)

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
