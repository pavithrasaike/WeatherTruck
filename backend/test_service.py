
from api.tomtom_service import get_truck_routes

try:
    routes = get_truck_routes(
        origin="Chennai",
        destination="Bengaluru",
        load_weight_lbs=25000
    )

    print("Number of routes:", len(routes))

    for route in routes:
        print("\nRoute:", route["route_id"])
        print("Distance:", route["distance_km"], "km")
        print("Duration:", route["duration_hours"], "hours")
        print("Number of map points:", len(route["coordinates"]))

except Exception as error:
    print("Error:", error)
