
from api.tomtom_service import get_truck_routes
from api.checkpoint_service import extract_checkpoints

try:
    routes = get_truck_routes(
        origin="Chennai",
        destination="Bengaluru",
        load_weight_lbs=25000
    )

    route = routes[0]

    checkpoints = extract_checkpoints(
        route,
        interval_miles=25
    )

    print("Checkpoint extraction successful!")

    print("\nRoute distance:", route["distance_km"], "km")
    print("Total checkpoints:", len(checkpoints))

    for checkpoint in checkpoints:
        print(
            "\nCheckpoint:", checkpoint["checkpoint_number"],
            "| Distance:", checkpoint["distance_miles"], "miles",
            "| Latitude:", checkpoint["latitude"],
            "| Longitude:", checkpoint["longitude"]
        )

except Exception as error:
    print("Error:", error)
