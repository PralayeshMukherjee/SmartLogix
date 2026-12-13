
from pydantic import BaseModel, Field
from typing import List, Tuple


class RouteRequest(BaseModel):
    coordinates: List[Tuple[float, float]]


class RouteResponse(BaseModel):
    distance_meters: float
    distance_km: float
    duration_seconds: float
    duration_minutes: float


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
