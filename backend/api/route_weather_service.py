
from datetime import datetime

from api.risk_service import calculate_checkpoint_risk
from api.tomtom_service import get_truck_routes
from api.checkpoint_service import extract_checkpoints
from api.weather_service import get_weather
from api.arrival_service import estimate_arrival_time


def get_route_weather(
    origin,
    destination,
    departure,
    load_weight_lbs,
    interval_miles=25
):
    print("STEP 1: Calling TomTom routes API")

    routes = get_truck_routes(
        origin=origin,
        destination=destination,
        load_weight_lbs=load_weight_lbs
    )

    print("STEP 2: TomTom routes received")

    results = []

    for route in routes:
        total_distance_miles = route["distance_km"] * 0.621371

        checkpoints = extract_checkpoints(
            route,
            interval_miles=interval_miles
        )

        checkpoint_results = []

        for checkpoint in checkpoints:
            arrival_time = estimate_arrival_time(
                departure=departure,
                checkpoint_distance_miles=checkpoint["distance_miles"],
                total_distance_miles=total_distance_miles,
                duration_hours=route["duration_hours"]
            )

            print(
                f"Fetching weather for route {route['route_id']}, "
                f"checkpoint {checkpoint['checkpoint_number']}"
            )

            weather = get_weather(
                latitude=checkpoint["latitude"],
                longitude=checkpoint["longitude"]
            )

            hourly = weather["hourly"]

            forecast_times = [
                datetime.fromisoformat(time)
                for time in hourly["time"]
            ]

            # Find weather closest to the truck's arrival time
            closest_index = min(
                range(len(forecast_times)),
                key=lambda i: abs(forecast_times[i] - arrival_time)
            )

            forecast_time = forecast_times[closest_index]

            difference_seconds = abs(
                (forecast_time - arrival_time).total_seconds()
            )

            if difference_seconds > 3600:
                raise ValueError(
                    f"No suitable hourly forecast for checkpoint "
                    f"{checkpoint['checkpoint_number']} "
                    f"of route {route['route_id']}. "
                    f"Departure may be outside the 3-day forecast."
                )

            # Existing arrival-time risk
            arrival_weather = {
                "wind_speed_mph": hourly["wind_speed_10m"][closest_index],
                "rain_inches": hourly["rain"][closest_index],
                "snowfall_cm": hourly["snowfall"][closest_index]
            }

            arrival_risk = calculate_checkpoint_risk(
                weather=arrival_weather,
                load_weight_lbs=load_weight_lbs
            )

            # NEW: Save risk and weather for every forecast hour
            hourly_forecast = []

            for index, forecast_time in enumerate(forecast_times):

                forecast_weather = {
                    "wind_speed_mph": hourly["wind_speed_10m"][index],
                    "rain_inches": hourly["rain"][index],
                    "snowfall_cm": hourly["snowfall"][index]
                }

                forecast_risk = calculate_checkpoint_risk(
                    weather=forecast_weather,
                    load_weight_lbs=load_weight_lbs
                )

                hourly_forecast.append({
                    "forecast_time": forecast_time.isoformat(),

                    "weather": {
                        "temperature_c": hourly["temperature_2m"][index],
                        "wind_speed_mph": hourly["wind_speed_10m"][index],
                        "precipitation_inches": hourly["precipitation"][index],
                        "rain_inches": hourly["rain"][index],
                        "snowfall_cm": hourly["snowfall"][index]
                    },

                    "risk": forecast_risk
                })

            checkpoint_results.append({
                **checkpoint,

                "estimated_arrival": arrival_time.isoformat(),

                "weather": {
                    "forecast_time": forecast_times[closest_index].isoformat(),
                    "temperature_c": hourly["temperature_2m"][closest_index],
                    "wind_speed_mph": hourly["wind_speed_10m"][closest_index],
                    "precipitation_inches": hourly["precipitation"][closest_index],
                    "rain_inches": hourly["rain"][closest_index],
                    "snowfall_cm": hourly["snowfall"][closest_index]
                },

                "risk": arrival_risk,

                # New data for the heatmap
                "hourly_forecast": hourly_forecast
            })

        results.append({
            "route_id": route["route_id"],
            "distance_km": route["distance_km"],
            "duration_hours": route["duration_hours"],
            "coordinates": route["coordinates"],
            "checkpoints": checkpoint_results
        })

    print("STEP 3: All route weather analysis completed")

    return results
