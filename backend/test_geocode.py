
import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("TOMTOM_API_KEY")

def get_coordinates(place):
    url = f"https://api.tomtom.com/search/2/geocode/{place}.json"

    params = {
        "key": api_key,
        "limit": 1,
        "countrySet": "IN"
    }

    response = requests.get(url, params=params)
    response.raise_for_status()

    results = response.json()["results"]

    if not results:
        raise ValueError(f"Location not found: {place}")

    position = results[0]["position"]

    return {
        "latitude": position["lat"],
        "longitude": position["lon"]
    }


origin = get_coordinates("Chennai")
destination = get_coordinates("Bengaluru")

print("Origin:", origin)
print("Destination:", destination)
