
from api.weather_service import get_weather

print("Testing WeatherAPI.com...")

try:
    result = get_weather(
        latitude=13.0827,
        longitude=80.2707
    )

    print("Weather API connection successful!")
    print("Hourly forecast available:", "hourly" in result)
    print("Number of forecast hours:", len(result["hourly"]["time"]))

    print("First forecast:")
    print("Time:", result["hourly"]["time"][0])
    print("Temperature:", result["hourly"]["temperature_2m"][0])
    print("Wind:", result["hourly"]["wind_speed_10m"][0])
    print("Rain:", result["hourly"]["rain"][0])
    print("Snow:", result["hourly"]["snowfall"][0])

except Exception as error:
    print("Error:", type(error).__name__, str(error))
