
import httpx

from fastapi import APIRouter, HTTPException

from app.api.schemas import (
    CVRPRequest,
    CVRPOptimizationResponse,
    CVRPRouteResponse,
    Coordinate
)

from app.services.osrm_service import osrm_service
from app.algorithms.cvrp_solver import cvrp_solver


router = APIRouter(
    prefix="/api/optimization",
    tags=["CVRP Optimization"]
)


@router.post("/cvrp", response_model=CVRPOptimizationResponse)
async def optimize_cvrp(request: CVRPRequest):

    if not request.vehicles:
        raise HTTPException(
            status_code=422,
            detail="At least one vehicle is required"
        )

    if not request.deliveries:
        raise HTTPException(
            status_code=422,
            detail="At least one delivery is required"
        )

    coordinates = [
        (request.depot.latitude, request.depot.longitude)
    ]

    for delivery in request.deliveries:
        coordinates.append(
            (delivery.latitude, delivery.longitude)
        )

    demands = [0]

    for delivery in request.deliveries:
        demands.append(delivery.demand)

    vehicle_capacities = [
        vehicle.capacity
        for vehicle in request.vehicles
    ]

    try:
        matrix = await osrm_service.get_distance_matrix(coordinates)

        distance_matrix = matrix["distances_meters"]

        result = cvrp_solver.solve(
            distance_matrix=distance_matrix,
            demands=demands,
            vehicle_capacities=vehicle_capacities
        )

        response_routes = []

        for route in result["routes"]:

            vehicle_index = route["vehicle_id"]
            route_indices = route["route_indices"]

            delivery_ids = []
            route_coordinates = []

            for node_index in route_indices:

                route_coordinates.append(
                    Coordinate(
                        latitude=coordinates[node_index][0],
                        longitude=coordinates[node_index][1]
                    )
                )

                if node_index > 0:
                    delivery_ids.append(
                        request.deliveries[node_index - 1].delivery_id
                    )

            response_routes.append(
                CVRPRouteResponse(
                    vehicle_id=request.vehicles[vehicle_index].vehicle_id,
                    delivery_ids=delivery_ids,
                    route_coordinates=route_coordinates,
                    total_load=route["total_load"],
                    total_distance_meters=route["total_distance_meters"],
                    total_distance_km=route["total_distance_km"]
                )
            )

        return CVRPOptimizationResponse(
            routes=response_routes,
            total_distance_meters=result["total_distance_meters"],
            total_distance_km=result["total_distance_km"]
        )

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
