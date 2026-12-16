
import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("TOMTOM_API_KEY")

if not api_key:
    print("TomTom API key not found. Check your .env file.")
    exit()

url = (
    "https://api.tomtom.com/routing/1/calculateRoute/"
    "13.0827,80.2707:12.9716,77.5946/json"
)


params = {
    "key": api_key,
    "travelMode": "truck",
    "vehicleWeight": 11340,
    "maxAlternatives": 2,
    "routeType": "fastest",
}


response = requests.get(url, params=params)

print("Status code:", response.status_code)

if response.status_code == 200:
    result = response.json()
    routes = result.get("routes", [])

    print("TomTom connected successfully!")
    print("Number of routes returned:", len(routes))

    for index, route in enumerate(routes, start=1):
        summary = route["summary"]

        print(f"\nRoute {index}")
        print("Distance:", round(summary["lengthInMeters"] / 1000, 2), "km")
        print(
            "Duration:",
            round(summary["travelTimeInSeconds"] / 3600, 2),
            "hours"
        )
else:
    print("API Error:", response.text)
