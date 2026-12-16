
from api.weather_service import get_weather

try:
    weather = get_weather(
        latitude=13.0720922,
        longitude=80.2018554
    )

    hourly = weather["hourly"]

    print("Weather API connected successfully!")

    print("\nAvailable forecast hours:", len(hourly["time"]))

    print("\nFirst forecast:")
    print("Time:", hourly["time"][0])
    print("Temperature:", hourly["temperature_2m"][0], "°C")
    print("Wind:", hourly["wind_speed_10m"][0], "mph")
    print("Precipitation:", hourly["precipitation"][0], "inches")
    print("Rain:", hourly["rain"][0], "inches")
    print("Snowfall:", hourly["snowfall"][0], "cm")

except Exception as error:
    print("Weather API error:", error)
