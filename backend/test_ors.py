
import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("ORS_API_KEY")

if not api_key:
    print("API key not found. Check your .env file.")
    exit()

url = "https://api.heigit.org/openrouteservice/v2/directions/driving-hgv"

headers = {
    "Authorization": api_key,
    "Content-Type": "application/json"
}


data = {
    "coordinates": [
        [80.2707, 13.0827],
        [77.5946, 12.9716]
    ],
    "alternative_routes": {
        "target_count": 3,
        "share_factor": 0.6,
        "weight_factor": 1.4
    }
}


response = requests.post(url, json=data, headers=headers)

print("Status code:", response.status_code)

if response.status_code == 200:
    result = response.json()
    print("Route API connected successfully!")
    print("Distance:", result["routes"][0]["summary"]["distance"] / 1000, "km")
    print("Duration:", result["routes"][0]["summary"]["duration"] / 3600, "hours")
else:
    print("API Error:", response.text)
