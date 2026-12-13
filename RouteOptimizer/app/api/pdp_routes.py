
import httpx

from fastapi import APIRouter, HTTPException

from app.api.schemas import (
    PDPRequest,
    PDPOptimizationResponse,
    PDPRouteResponse,
    PDPStopResponse,
    Coordinate
)

from app.services.osrm_service import osrm_service
from app.algorithms.pdp_solver import pdp_solver


router = APIRouter(
    prefix="/api/optimization",
    tags=["Pickup and Delivery Optimization"]
)


@router.post("/pdp", response_model=PDPOptimizationResponse)
async def optimize_pdp(request: PDPRequest):

    if not request.vehicles:
        raise HTTPException(
            status_code=422,
            detail="At least one vehicle is required"
        )

    if not request.pickup_delivery_pairs:
        raise HTTPException(
            status_code=422,
            detail="At least one pickup-delivery pair is required"
        )

    coordinates = [
        (request.depot.latitude, request.depot.longitude)
    ]

    demands = [0]
    pickup_delivery_pairs = []

    for pair in request.pickup_delivery_pairs:

        pickup_index = len(coordinates)

        coordinates.append(
            (pair.pickup.latitude, pair.pickup.longitude)
        )

        demands.append(pair.demand)

        delivery_index = len(coordinates)

        coordinates.append(
            (pair.delivery.latitude, pair.delivery.longitude)
        )

        demands.append(-pair.demand)

        pickup_delivery_pairs.append(
            (pickup_index, delivery_index)
        )

    vehicle_capacities = [
        vehicle.capacity
        for vehicle in request.vehicles
    ]

    try:
        matrix = await osrm_service.get_distance_matrix(coordinates)

        distance_matrix = matrix["distances_meters"]

        if any(
            distance is None
            for row in distance_matrix
            for distance in row
        ):
            raise ValueError(
                "Distance matrix contains unreachable locations"
            )

        distance_matrix = [
            [int(round(distance)) for distance in row]
            for row in distance_matrix
        ]

        result = pdp_solver.solve(
            distance_matrix=distance_matrix,
            demands=demands,
            pickup_delivery_pairs=pickup_delivery_pairs,
            vehicle_capacities=vehicle_capacities
        )

        response_routes = []

        for route in result["routes"]:

            vehicle_index = route["vehicle_id"]

            route_coordinates = []
            stops = []
            pickup_delivery_ids = []

            for stop in route["route"]:

                node_index = stop["location_index"]

                route_coordinates.append(
                    Coordinate(
                        latitude=coordinates[node_index][0],
                        longitude=coordinates[node_index][1]
                    )
                )

                stops.append(
                    PDPStopResponse(
                        location_index=node_index,
                        load_before_visit=stop["load_before_visit"]
                    )
                )

                if node_index > 0:

                    pair_index = (node_index - 1) // 2

                    location = (
                        request.pickup_delivery_pairs[pair_index]
                    )

                    if node_index % 2 == 1:
                        pickup_delivery_ids.append(
                            location.pickup.location_id
                        )
                    else:
                        pickup_delivery_ids.append(
                            location.delivery.location_id
                        )

            response_routes.append(
                PDPRouteResponse(
                    vehicle_id=request.vehicles[vehicle_index].vehicle_id,
                    pickup_delivery_ids=pickup_delivery_ids,
                    route_coordinates=route_coordinates,
                    stops=stops,
                    final_load=route["final_load"],
                    total_distance_meters=route["total_distance_meters"],
                    total_distance_km=route["total_distance_km"]
                )
            )

        return PDPOptimizationResponse(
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
