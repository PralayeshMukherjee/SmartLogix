import httpx

from fastapi import APIRouter, HTTPException

from app.api.schemas import RouteRequest, TSPOptimizationResponse
from app.services.osrm_service import osrm_service
from app.algorithms.tsp_solver import tsp_solver


router = APIRouter(
    prefix="/api/optimization",
    tags=["Optimization"]
)


@router.post("/tsp", response_model=TSPOptimizationResponse)
async def optimize_tsp(request: RouteRequest):

    coordinates = [
        (point.latitude, point.longitude)
        for point in request.coordinates
    ]

    try:
        matrix = await osrm_service.get_distance_matrix(coordinates)

        distance_matrix = matrix["distances_meters"]
        duration_matrix = matrix["durations_seconds"]

        result = tsp_solver.solve(distance_matrix)

        route_indices = result["route"]

        total_duration = 0

        for index in range(len(route_indices) - 1):

            from_location = route_indices[index]
            to_location = route_indices[index + 1]

            duration = duration_matrix[from_location][to_location]

            if duration is None:
                raise ValueError(
                    "The optimized route contains an unreachable road segment"
                )

            total_duration += duration

        ordered_coordinates = [
            request.coordinates[index]
            for index in route_indices
        ]

        return {
            "route_indices": route_indices,
            "ordered_coordinates": ordered_coordinates,
            "total_distance_meters": result["total_distance_meters"],
            "total_distance_km": result["total_distance_km"],
            "total_duration_seconds": round(total_duration, 2),
            "total_duration_minutes": round(total_duration / 60, 2)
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