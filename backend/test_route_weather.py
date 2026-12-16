
from api.route_weather_service import get_route_weather

try:

    routes = get_route_weather(
        origin="Chennai",
        destination="Bengaluru",
        departure="2026-12-17T12:08",
        load_weight_lbs=25000,
        interval_miles=25
    )

    print("\nROUTE WEATHER ANALYSIS SUCCESSFUL!")

    for route in routes:

        print("\n================================")
        print("ROUTE:", route["route_id"])
        print("Distance:", route["distance_km"], "km")
        print("Duration:", route["duration_hours"], "hours")

        print("Total checkpoints:", len(route["checkpoints"]))

        for checkpoint in route["checkpoints"]:

            weather = checkpoint["weather"]

            print("\nCheckpoint:", checkpoint["checkpoint_number"])
            print("Distance:", checkpoint["distance_miles"], "miles")
            print("Arrival:", checkpoint["estimated_arrival"])

            print("Wind:", weather["wind_speed_mph"], "mph")
            print("Rain:", weather["rain_inches"], "inches")
            print("Snow:", weather["snowfall_cm"], "cm")
            print(f"Wind Risk: {checkpoint['risk']['wind_risk']}")
            print(f"Rain Risk: {checkpoint['risk']['rain_risk']}")
            print(f"Snow Risk: {checkpoint['risk']['snow_risk']}")
            print(f"Overall Risk: {checkpoint['risk']['overall_risk']}")

except Exception as error:
    print("\nERROR:", error)
