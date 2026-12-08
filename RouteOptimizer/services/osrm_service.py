
import httpx

from app.config import settings


class OSRMService:

    def __init__(self):
        self.base_url = settings.OSRM_BASE_URL
        self.profile = settings.OSRM_PROFILE
        self.timeout = settings.REQUEST_TIMEOUT

    async def get_route(self, coordinates: list[tuple[float, float]]):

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

            response = await client.get(
                url,
                params=params
            )

            response.raise_for_status()

            result = response.json()

        if result.get("code") != "Ok":
            raise ValueError("Unable to calculate road route")

        route = result["routes"][0]

        return {
            "distance_meters": route["distance"],
            "duration_seconds": route["duration"]
        }


osrm_service = OSRMService()
