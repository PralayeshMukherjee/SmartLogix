
from pydantic import BaseModel, Field
from typing import List, Tuple


class Coordinate(BaseModel):
    latitude: float
    longitude: float


# OSRM schemas

class RouteRequest(BaseModel):
    coordinates: List[Coordinate]


class RouteResponse(BaseModel):
    distance_meters: float
    distance_km: float
    duration_seconds: float
    duration_minutes: float


class DistanceMatrixResponse(BaseModel):
    distances_meters: List[List[float]]
    durations_seconds: List[List[float]]


# TSP schemas

class TSPOptimizationResponse(BaseModel):
    route_indices: List[int]
    ordered_coordinates: List[Coordinate]
    total_distance_meters: float
    total_distance_km: float
    total_duration_seconds: float
    total_duration_minutes: float


# Dynamic optimization schemas

class DynamicDelivery(BaseModel):
    delivery_id: str
    latitude: float
    longitude: float
    demand: int = Field(gt=0)


class DynamicVehicle(BaseModel):
    vehicle_id: str
    current_latitude: float
    current_longitude: float
    remaining_capacity: int = Field(ge=0)
    available: bool = True


class DynamicRouteRequest(BaseModel):
    vehicles: List[DynamicVehicle]
    pending_deliveries: List[DynamicDelivery]
    depot: Tuple[float, float]


class DynamicRouteResponse(BaseModel):
    vehicle_id: str
    delivery_ids: List[str]
    route_coordinates: List[Tuple[float, float]]
    total_distance_meters: float
    total_duration_seconds: float


class DynamicOptimizationResponse(BaseModel):
    routes: List[DynamicRouteResponse]
    total_distance_meters: float
    total_duration_seconds: float



# CVRP schemas

class CVRPVehicle(BaseModel):
    vehicle_id: str
    capacity: int = Field(gt=0)


class CVRPDelivery(BaseModel):
    delivery_id: str
    latitude: float
    longitude: float
    demand: int = Field(gt=0)


class CVRPRequest(BaseModel):
    depot: Coordinate
    vehicles: List[CVRPVehicle]
    deliveries: List[CVRPDelivery]


class CVRPRouteResponse(BaseModel):
    vehicle_id: str
    delivery_ids: List[str]
    route_coordinates: List[Coordinate]
    total_load: int
    total_distance_meters: float
    total_distance_km: float


class CVRPOptimizationResponse(BaseModel):
    routes: List[CVRPRouteResponse]
    total_distance_meters: float
    total_distance_km: float



# VRPTW schemas

class VRPTWVehicle(BaseModel):
    vehicle_id: str
    capacity: int = Field(gt=0)
    start_time: int = Field(ge=0)
    end_time: int = Field(gt=0)


class VRPTWDelivery(BaseModel):
    delivery_id: str
    latitude: float
    longitude: float
    demand: int = Field(gt=0)
    earliest_time: int = Field(ge=0)
    latest_time: int = Field(gt=0)


class VRPTWRequest(BaseModel):
    depot: Coordinate
    depot_time_window: Tuple[int, int]
    vehicles: List[VRPTWVehicle]
    deliveries: List[VRPTWDelivery]


class VRPTWStopResponse(BaseModel):
    location_index: int
    arrival_time_seconds: int


class VRPTWRouteResponse(BaseModel):
    vehicle_id: str
    delivery_ids: List[str]
    route_coordinates: List[Coordinate]
    stops: List[VRPTWStopResponse]
    total_load: int
    total_duration_seconds: int


class VRPTWOptimizationResponse(BaseModel):
    routes: List[VRPTWRouteResponse]
    total_duration_seconds: int



# PDP schemas

class PDPVehicle(BaseModel):
    vehicle_id: str
    capacity: int = Field(gt=0)


class PDPLocation(BaseModel):
    location_id: str
    latitude: float
    longitude: float


class PDPPair(BaseModel):
    pickup: PDPLocation
    delivery: PDPLocation
    demand: int = Field(gt=0)


class PDPRequest(BaseModel):
    depot: Coordinate
    vehicles: List[PDPVehicle]
    pickup_delivery_pairs: List[PDPPair]


class PDPStopResponse(BaseModel):
    location_index: int
    load_before_visit: int


class PDPRouteResponse(BaseModel):
    vehicle_id: str
    pickup_delivery_ids: List[str]
    route_coordinates: List[Coordinate]
    stops: List[PDPStopResponse]
    final_load: int
    total_distance_meters: float
    total_distance_km: float


class PDPOptimizationResponse(BaseModel):
    routes: List[PDPRouteResponse]
    total_distance_meters: float
    total_distance_km: float
