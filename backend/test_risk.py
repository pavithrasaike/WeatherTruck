
from api.risk_service import calculate_checkpoint_risk


test_cases = [
    {
        "name": "Clear weather",
        "weather": {
            "wind_speed_mph": 10,
            "rain_inches": 0,
            "snowfall_cm": 0
        },
        "load": 25000
    },
    {
        "name": "Moderate wind",
        "weather": {
            "wind_speed_mph": 28,
            "rain_inches": 0,
            "snowfall_cm": 0
        },
        "load": 25000
    },
    {
        "name": "Heavy rain",
        "weather": {
            "wind_speed_mph": 10,
            "rain_inches": 0.6,
            "snowfall_cm": 0
        },
        "load": 25000
    },
    {
        "name": "Severe wind with heavy load",
        "weather": {
            "wind_speed_mph": 48,
            "rain_inches": 0,
            "snowfall_cm": 0
        },
        "load": 35000
    },
    {
        "name": "High wind with very heavy load",
        "weather": {
            "wind_speed_mph": 40,
            "rain_inches": 0,
            "snowfall_cm": 0
        },
        "load": 45000
    },
    {
        "name": "Extreme wind",
        "weather": {
            "wind_speed_mph": 60,
            "rain_inches": 0,
            "snowfall_cm": 0
        },
        "load": 25000
    }
]


for case in test_cases:

    result = calculate_checkpoint_risk(
        weather=case["weather"],
        load_weight_lbs=case["load"]
    )

    print("\nTest:", case["name"])
    print("Wind risk:", result["wind_risk"])
    print("Rain risk:", result["rain_risk"])
    print("Snow risk:", result["snow_risk"])
    print("Overall risk:", result["overall_risk"])
