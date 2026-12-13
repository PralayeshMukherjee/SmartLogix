
from app.api.schemas import DynamicRouteRequest
from app.services.osrm_service import osrm_service


async def build_dynamic_distance_matrix(request: DynamicRouteRequest):

    available_vehicles = [
        vehicle for vehicle in request.vehicles
        if vehicle.available
    ]

    if not available_vehicles:
        raise ValueError("No available vehicles for route planning")

    coordinates = []

    for vehicle in available_vehicles:
        coordinates.append((
            vehicle.current_latitude,
            vehicle.current_longitude
        ))

    for delivery in request.pending_deliveries:
        coordinates.append((
            delivery.latitude,
            delivery.longitude
        ))

    coordinates.append(request.depot)

    matrix = await osrm_service.get_distance_matrix(coordinates)

    distances = matrix["distances_meters"]
    durations = matrix["durations_seconds"]

    for row in distances:
        if any(value is None for value in row):
            raise ValueError("OSRM returned unreachable locations in distance matrix")

    for row in durations:
        if any(value is None for value in row):
            raise ValueError("OSRM returned unreachable locations in duration matrix")

    vehicle_count = len(available_vehicles)
    delivery_count = len(request.pending_deliveries)

    delivery_start_index = vehicle_count
    depot_index = vehicle_count + delivery_count

    return {
        "vehicle_ids": [
            vehicle.vehicle_id for vehicle in available_vehicles
        ],
        "delivery_ids": [
            delivery.delivery_id for delivery in request.pending_deliveries
        ],
        "coordinates": coordinates,
        "distances_meters": distances,
        "durations_seconds": durations,
        "vehicle_start_indices": list(range(vehicle_count)),
        "delivery_indices": list(
            range(delivery_start_index, depot_index)
        ),
        "depot_index": depot_index
    }
