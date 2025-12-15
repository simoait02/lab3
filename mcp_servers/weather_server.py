from datetime import datetime

from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

SERVICE_TITLE = "Weather MCP"
HOST = "0.0.0.0"
PORT = 3335

app = FastAPI(title=SERVICE_TITLE)


class WeatherRequest(BaseModel):
    destination: str
    month: int | None = None


WEATHER_DATA: dict[str, dict[str, dict[str, object]]] = {
    "barcelona": {
        "winter": {"temp": "10-15°C", "condition": "Mild, occasional rain", "outdoor_friendly": True},
        "spring": {"temp": "15-20°C", "condition": "Pleasant and sunny", "outdoor_friendly": True},
        "summer": {"temp": "25-30°C", "condition": "Hot and sunny", "outdoor_friendly": True},
        "fall": {"temp": "15-22°C", "condition": "Mild with some rain", "outdoor_friendly": True},
    },
    "paris": {
        "winter": {"temp": "3-8°C", "condition": "Cold and rainy", "outdoor_friendly": False},
        "spring": {"temp": "10-16°C", "condition": "Beautiful and mild", "outdoor_friendly": True},
        "summer": {"temp": "20-25°C", "condition": "Warm and pleasant", "outdoor_friendly": True},
        "fall": {"temp": "10-15°C", "condition": "Cool and rainy", "outdoor_friendly": False},
    },
    "tokyo": {
        "winter": {"temp": "5-12°C", "condition": "Cold but dry", "outdoor_friendly": False},
        "spring": {"temp": "15-20°C", "condition": "Cherry blossom season", "outdoor_friendly": True},
        "summer": {"temp": "25-30°C", "condition": "Hot and humid", "outdoor_friendly": True},
        "fall": {"temp": "15-22°C", "condition": "Comfortable and beautiful", "outdoor_friendly": True},
    },
}

DEFAULT_WEATHER: dict[str, object] = {"temp": "15-25°C", "condition": "Variable", "outdoor_friendly": True}


def month_to_season(month: int) -> str:
    if month in (12, 1, 2):
        return "winter"
    if month in (3, 4, 5):
        return "spring"
    if month in (6, 7, 8):
        return "summer"
    return "fall"


def resolve_month(requested_month: int | None) -> int:
    return requested_month if requested_month is not None else datetime.now().month


def get_weather_for_destination(destination_key: str, season: str) -> dict[str, object]:
    destination_data = WEATHER_DATA.get(destination_key)
    if destination_data is None:
        return DEFAULT_WEATHER
    return destination_data.get(season, DEFAULT_WEATHER)


@app.post("/get_weather")
def get_weather(request: WeatherRequest) -> dict[str, object]:
    month = resolve_month(request.month)
    season = month_to_season(month)
    destination_key = request.destination.lower()

    weather = get_weather_for_destination(destination_key, season)

    return {
        "destination": request.destination,
        "month": month,
        "season": season,
        **weather,
    }


@app.get("/")
def root() -> dict[str, str]:
    return {"service": "Weather Service", "status": "running"}


if __name__ == "__main__":
    print(f"🚀 Weather Service running on http://localhost:{PORT}")
    uvicorn.run(app, host=HOST, port=PORT)