
from fastapi import APIRouter, HTTPException

from app.api.schemas import (
    DynamicRouteRequest,
    DynamicOptimizationResponse,
    DynamicRouteResponse
)

from app.services.dynamic_route_service import (
    build_dynamic_distance_matrix
)

from app.algorithms.dynamic_solver import solve_dynamic_cvrp


router = APIRouter(
    prefix="/api/optimization",
    tags=["Dynamic Optimization"]
)


@router.post("/dynamic", response_model=DynamicOptimizationResponse)
async def optimize_dynamic_routes(request: DynamicRouteRequest):

    try:
        matrix_data = await build_dynamic_distance_matrix(request)

        vehicle_count = len(matrix_data["vehicle_ids"])
        delivery_count = len(matrix_data["delivery_ids"])

        if delivery_count == 0:
            raise ValueError("No pending deliveries available")

        demands = []

        for vehicle in request.vehicles:
            if vehicle.available:
                demands.append(0)

        for delivery in request.pending_deliveries:
            demands.append(delivery.demand)

        demands.append(0)

        vehicle_capacities = [
            vehicle.remaining_capacity
            for vehicle in request.vehicles
            if vehicle.available
        ]

        routes = solve_dynamic_cvrp(
            distance_matrix=matrix_data["distances_meters"],
            demands=demands,
            vehicle_capacities=vehicle_capacities,
            vehicle_start_indices=matrix_data["vehicle_start_indices"],
            depot_index=matrix_data["depot_index"]
        )

        response_routes = []

        total_distance = 0
        total_duration = 0

        for route in routes:

            vehicle_index = route["vehicle_index"]
            route_indices = route["route_indices"]

            delivery_ids = []
            route_coordinates = []

            route_duration = 0

            for node_index in route_indices:

                route_coordinates.append(
                    matrix_data["coordinates"][node_index]
                )

                if vehicle_count <= node_index < vehicle_count + delivery_count:
                    delivery_ids.append(
                        matrix_data["delivery_ids"][
                            node_index - vehicle_count
                        ]
                    )

            for i in range(len(route_indices) - 1):
                from_node = route_indices[i]
                to_node = route_indices[i + 1]

                route_duration += matrix_data["durations_seconds"][from_node][to_node]

            route_distance = route["total_distance_meters"]

            response_routes.append(
                DynamicRouteResponse(
                    vehicle_id=matrix_data["vehicle_ids"][vehicle_index],
                    delivery_ids=delivery_ids,
                    route_coordinates=route_coordinates,
                    total_distance_meters=route_distance,
                    total_duration_seconds=route_duration
                )
            )

            total_distance += route_distance
            total_duration += route_duration

        return DynamicOptimizationResponse(
            routes=response_routes,
            total_distance_meters=total_distance,
            total_duration_seconds=total_duration
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Dynamic optimization failed: {str(error)}"
        )
