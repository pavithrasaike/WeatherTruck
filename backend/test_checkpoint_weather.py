
from datetime import datetime

from api.tomtom_service import get_truck_routes
from api.checkpoint_service import extract_checkpoints
from api.weather_service import get_weather
from api.arrival_service import estimate_arrival_time


try:
    # Get Route 1
    routes = get_truck_routes(
        origin="Chennai",
        destination="Bengaluru",
        load_weight_lbs=25000
    )

    route = routes[0]

    # Extract checkpoints
    checkpoints = extract_checkpoints(
        route,
        interval_miles=25
    )

    # Select the first 25-mile checkpoint
    checkpoint = checkpoints[1]

    total_distance_miles = route["distance_km"] * 0.621371

    # Estimate arrival time
    arrival_time = estimate_arrival_time(
        departure="2026-12-25T12:08",
        checkpoint_distance_miles=checkpoint["distance_miles"],
        total_distance_miles=total_distance_miles,
        duration_hours=route["duration_hours"]
    )

    print("Checkpoint:", checkpoint["checkpoint_number"])
    print("Distance:", checkpoint["distance_miles"], "miles")
    print("Estimated arrival:", arrival_time)

    # Get weather at checkpoint
    weather = get_weather(
        latitude=checkpoint["latitude"],
        longitude=checkpoint["longitude"]
    )

    hourly = weather["hourly"]

    # Find the closest forecast hour
    forecast_times = [
        datetime.fromisoformat(time)
        for time in hourly["time"]
    ]

    closest_index = min(
        range(len(forecast_times)),
        key=lambda i: abs(forecast_times[i] - arrival_time)
    )

    forecast_time = forecast_times[closest_index]

    # Ensure the requested time is actually covered
    if abs(forecast_time - arrival_time).total_seconds() > 3600:
        raise ValueError("No suitable hourly forecast for checkpoint arrival.")

    print("\nWeather at checkpoint:")
    print("Forecast time:", forecast_time)
    print("Temperature:", hourly["temperature_2m"][closest_index], "°C")
    print("Wind:", hourly["wind_speed_10m"][closest_index], "mph")
    print("Precipitation:", hourly["precipitation"][closest_index], "inches")
    print("Rain:", hourly["rain"][closest_index], "inches")
    print("Snowfall:", hourly["snowfall"][closest_index], "cm")

except Exception as error:
    print("Error:", error)
