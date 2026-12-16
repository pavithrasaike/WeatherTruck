
import os
import requests

from dotenv import load_dotenv

load_dotenv()

WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")


def get_weather(latitude, longitude):
    """
    Fetch a 3-day hourly weather forecast
    for one checkpoint using WeatherAPI.com.
    """

    if not WEATHER_API_KEY:
        raise ValueError("WEATHER_API_KEY is missing from .env")

    url = "https://api.weatherapi.com/v1/forecast.json"

    params = {
        "key": WEATHER_API_KEY,
        "q": f"{latitude},{longitude}",
        "days": 3,
        "aqi": "no",
        "alerts": "no"
    }

    response = requests.get(
        url,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    hourly_data = []

    for forecast_day in data["forecast"]["forecastday"]:
        for hour in forecast_day["hour"]:

            snow_cm = hour["snow_cm"]
            precipitation_inches = hour["precip_in"]

            hourly_data.append({
                "time": hour["time"],
                "temperature_2m": hour["temp_c"],
                "wind_speed_10m": hour["wind_mph"],
                "precipitation": precipitation_inches,

                # Approximation: treat precipitation as rain
                # only when snowfall is zero.
                "rain": (
                    precipitation_inches
                    if snow_cm == 0 else 0
                ),

                "snowfall": snow_cm
            })

    return {
        "hourly": {
            "time": [hour["time"] for hour in hourly_data],
            "temperature_2m": [
                hour["temperature_2m"] for hour in hourly_data
            ],
            "wind_speed_10m": [
                hour["wind_speed_10m"] for hour in hourly_data
            ],
            "precipitation": [
                hour["precipitation"] for hour in hourly_data
            ],
            "rain": [
                hour["rain"] for hour in hourly_data
            ],
            "snowfall": [
                hour["snowfall"] for hour in hourly_data
            ]
        }
    }
