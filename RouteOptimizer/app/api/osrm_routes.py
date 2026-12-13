
import httpx

from fastapi import APIRouter, HTTPException

from app.api.schemas import RouteRequest, RouteResponse

from services.osrm_service import osrm_service
from app.api.schemas import DistanceMatrixResponse
from app.api.schemas import RouteRequest, RouteResponse


router = APIRouter(
    prefix="/api/osrm",
    tags=["OSRM"]
)


@router.post("/route", response_model=RouteResponse)
async def calculate_route(request: RouteRequest):

    coordinates = [
        (point.latitude, point.longitude)
        for point in request.coordinates
    ]

    try:
        result = await osrm_service.get_route(coordinates)

        return {
            "distance_meters": result["distance_meters"],
            "distance_km": round(
                result["distance_meters"] / 1000, 2
            ),
            "duration_seconds": result["duration_seconds"],
            "duration_minutes": round(
                result["duration_seconds"] / 60, 2
            )
        }

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="OSRM request timed out"
        )

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="Unable to communicate with OSRM"
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

@router.post("/matrix", response_model=DistanceMatrixResponse)
async def generate_distance_matrix(request: RouteRequest):

    coordinates = [
        (point.latitude, point.longitude)
        for point in request.coordinates
    ]

    try:
        result = await osrm_service.get_distance_matrix(coordinates)

        return result

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="OSRM request timed out"
        )

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="Unable to communicate with OSRM"
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )