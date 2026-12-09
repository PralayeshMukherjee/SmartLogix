from pydantic import BaseModel, Field


class Coordinate(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class RouteRequest(BaseModel):
    coordinates: list[Coordinate] = Field(min_length=2)


class RouteResponse(BaseModel):
    distance_meters: float
    distance_km: float
    duration_seconds: float
    duration_minutes: float

class DistanceMatrixResponse(BaseModel):
    distances_meters: list[list[float | None]]
    durations_seconds: list[list[float | None]]

class TSPOptimizationResponse(BaseModel):
    route_indices: list[int]
    ordered_coordinates: list[Coordinate]
    total_distance_meters: float
    total_distance_km: float
    total_duration_seconds: float
    total_duration_minutes: float