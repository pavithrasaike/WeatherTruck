
import os
import requests
from dotenv import load_dotenv

load_dotenv()

TOMTOM_API_KEY = os.getenv("TOMTOM_API_KEY")


def get_coordinates(place):
    """Convert a city or place name into latitude and longitude."""

    url = f"https://api.tomtom.com/search/2/geocode/{place}.json"

    params = {
        "key": TOMTOM_API_KEY,
        "limit": 1,
        "countrySet": "IN"
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    results = response.json().get("results", [])

    if not results:
        raise ValueError(f"Location not found: {place}")

    position = results[0]["position"]

    return {
        "latitude": position["lat"],
        "longitude": position["lon"]
    }


def get_truck_routes(origin, destination, load_weight_lbs):
    """Get three truck route alternatives from TomTom."""

    origin_coordinates = get_coordinates(origin)
    destination_coordinates = get_coordinates(destination)

    # Convert pounds into kilograms.
    load_weight_kg = round(float(load_weight_lbs) * 0.45359237)

    start = (
        f"{origin_coordinates['latitude']},"
        f"{origin_coordinates['longitude']}"
    )

    end = (
        f"{destination_coordinates['latitude']},"
        f"{destination_coordinates['longitude']}"
    )

    url = (
        "https://api.tomtom.com/routing/1/calculateRoute/"
        f"{start}:{end}/json"
    )

    params = {
        "key": TOMTOM_API_KEY,
        "travelMode": "truck",
        "vehicleWeight": load_weight_kg,
        "maxAlternatives": 2,
        "routeType": "fastest"
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    result = response.json()

    routes = []

    for index, route in enumerate(result.get("routes", []), start=1):
        summary = route["summary"]

        routes.append({
            "route_id": index,
            "distance_km": round(
                summary["lengthInMeters"] / 1000, 2
            ),
            "duration_hours": round(
                summary["travelTimeInSeconds"] / 3600, 2
            ),
            "coordinates": [
                {
                    "latitude": point["latitude"],
                    "longitude": point["longitude"]
                }
                for leg in route.get("legs", [])
                for point in leg.get("points", [])
            ]
        })

    return routes
