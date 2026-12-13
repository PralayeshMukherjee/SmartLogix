
import httpx

from fastapi import APIRouter, HTTPException

from app.api.schemas import (
    VRPTWRequest,
    VRPTWOptimizationResponse,
    VRPTWRouteResponse,
    VRPTWStopResponse,
    Coordinate
)

from app.services.osrm_service import osrm_service
from app.algorithms.vrptw_solver import vrptw_solver


router = APIRouter(
    prefix="/api/optimization",
    tags=["VRPTW Optimization"]
)


@router.post("/vrptw", response_model=VRPTWOptimizationResponse)
async def optimize_vrptw(request: VRPTWRequest):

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

    if (
        request.depot_time_window[0] < 0
        or request.depot_time_window[1] < request.depot_time_window[0]
    ):
        raise HTTPException(
            status_code=422,
            detail="Invalid depot time window"
        )

    for delivery in request.deliveries:
        if delivery.latest_time < delivery.earliest_time:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid time window for {delivery.delivery_id}"
            )

    coordinates = [
        (request.depot.latitude, request.depot.longitude)
    ]

    for delivery in request.deliveries:
        coordinates.append(
            (delivery.latitude, delivery.longitude)
        )

    demands = [0]

    time_windows = [
        request.depot_time_window
    ]

    for delivery in request.deliveries:
        demands.append(delivery.demand)

        time_windows.append(
            (delivery.earliest_time, delivery.latest_time)
        )

    vehicle_capacities = [
        vehicle.capacity
        for vehicle in request.vehicles
    ]

    vehicle_start_times = [
        vehicle.start_time
        for vehicle in request.vehicles
    ]

    vehicle_end_times = [
        vehicle.end_time
        for vehicle in request.vehicles
    ]

    try:
        matrix = await osrm_service.get_distance_matrix(coordinates)

        duration_matrix = matrix["durations_seconds"]

        if any(
            duration is None
            for row in duration_matrix
            for duration in row
        ):
            raise ValueError(
                "Travel time matrix contains unreachable locations"
            )

        time_matrix = [
            [int(round(duration)) for duration in row]
            for row in duration_matrix
        ]

        result = vrptw_solver.solve(
            time_matrix=time_matrix,
            time_windows=time_windows,
            vehicle_capacities=vehicle_capacities,
            demands=demands,
            vehicle_start_times=vehicle_start_times,
            vehicle_end_times=vehicle_end_times
        )

        response_routes = []

        for route in result["routes"]:

            vehicle_index = route["vehicle_id"]

            delivery_ids = []
            route_coordinates = []
            stops = []

            for stop in route["route"]:

                node_index = stop["location_index"]

                route_coordinates.append(
                    Coordinate(
                        latitude=coordinates[node_index][0],
                        longitude=coordinates[node_index][1]
                    )
                )

                stops.append(
                    VRPTWStopResponse(
                        location_index=node_index,
                        arrival_time_seconds=stop["arrival_time_seconds"]
                    )
                )

                if node_index > 0:
                    delivery_ids.append(
                        request.deliveries[node_index - 1].delivery_id
                    )

            response_routes.append(
                VRPTWRouteResponse(
                    vehicle_id=request.vehicles[vehicle_index].vehicle_id,
                    delivery_ids=delivery_ids,
                    route_coordinates=route_coordinates,
                    stops=stops,
                    total_load=route["total_load"],
                    total_duration_seconds=route["total_duration_seconds"]
                )
            )

        return VRPTWOptimizationResponse(
            routes=response_routes,
            total_duration_seconds=result["total_duration_seconds"]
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
