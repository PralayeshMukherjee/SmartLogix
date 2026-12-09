
import httpx

from app.config import settings


class OSRMService:

    def __init__(self):
        self.base_url = settings.OSRM_BASE_URL
        self.profile = settings.OSRM_PROFILE
        self.timeout = settings.REQUEST_TIMEOUT

    async def get_route(self, coordinates: list[tuple[float, float]]):

        if len(coordinates) < 2:
            raise ValueError("At least two coordinates are required")

        coordinate_string = ";".join(
            f"{longitude},{latitude}"
            for latitude, longitude in coordinates
        )

        url = (
            f"{self.base_url}/route/v1/"
            f"{self.profile}/{coordinate_string}"
        )

        params = {
            "overview": "false",
            "steps": "false"
        }

        async with httpx.AsyncClient(
            timeout=self.timeout
        ) as client:

            response = await client.get(url, params=params)
            response.raise_for_status()
            result = response.json()

        routes = result.get("routes", [])

        if result.get("code") != "Ok" or not routes:
            raise ValueError(
                result.get("message", "Unable to calculate road route")
            )

        route = routes[0]

        return {
            "distance_meters": route["distance"],
            "duration_seconds": route["duration"]
        }
    async def get_distance_matrix(self, coordinates: list[tuple[float, float]]):

        if len(coordinates) < 2:
            raise ValueError("At least two coordinates are required")

        coordinate_string = ";".join(
            f"{longitude},{latitude}"
            for latitude, longitude in coordinates
        )

        url = (
            f"{self.base_url}/table/v1/"
            f"{self.profile}/{coordinate_string}"
        )

        params = {
            "annotations": "distance,duration"
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            result = response.json()

        if result.get("code") != "Ok":
            raise ValueError(
                result.get("message", "Unable to generate distance matrix")
            )

        return {
            "distances_meters": result["distances"],
            "durations_seconds": result["durations"]
        }


osrm_service = OSRMService()