
import math


def calculate_distance(lat1, lon1, lat2, lon2):
    """
    Calculate distance between two coordinates using Haversine formula.
    Returns distance in miles.
    """

    earth_radius_miles = 3958.8

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return earth_radius_miles * c


def extract_checkpoints(route, interval_miles=25):
    """
    Extract checkpoints at regular distance intervals along a route.
    Always includes the starting point and destination.
    """

    if interval_miles not in [10, 25, 50]:
        raise ValueError("Interval must be 10, 25, or 50 miles.")

    coordinates = route.get("coordinates", [])

    if len(coordinates) < 2:
        raise ValueError("Route must contain at least two coordinates.")

    checkpoints = []

    total_distance = 0
    next_checkpoint = 0

    first_point = coordinates[0]

    checkpoints.append({
        "checkpoint_number": 1,
        "distance_miles": 0,
        "latitude": first_point["latitude"],
        "longitude": first_point["longitude"]
    })

    for index in range(1, len(coordinates)):

        previous = coordinates[index - 1]
        current = coordinates[index]

        segment_distance = calculate_distance(
            previous["latitude"],
            previous["longitude"],
            current["latitude"],
            current["longitude"]
        )

        previous_distance = total_distance
        total_distance += segment_distance

        while next_checkpoint + interval_miles <= total_distance:

            next_checkpoint += interval_miles

            checkpoints.append({
                "checkpoint_number": len(checkpoints) + 1,
                "distance_miles": round(next_checkpoint, 2),
                "latitude": current["latitude"],
                "longitude": current["longitude"]
            })

    # Always include the destination.
    last_point = coordinates[-1]

    if checkpoints[-1]["distance_miles"] != round(total_distance, 2):
        checkpoints.append({
            "checkpoint_number": len(checkpoints) + 1,
            "distance_miles": round(total_distance, 2),
            "latitude": last_point["latitude"],
            "longitude": last_point["longitude"]
        })

    return checkpoints
