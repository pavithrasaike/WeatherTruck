
RISK_ORDER = {
    "Low": 0,
    "Moderate": 1,
    "High": 2,
    "Severe": 3,
    "No Travel": 4
}


def classify_wind(wind_mph):
    if wind_mph < 25:
        return "Low"
    elif wind_mph < 35:
        return "Moderate"
    elif wind_mph < 45:
        return "High"
    elif wind_mph < 55:
        return "Severe"
    else:
        return "No Travel"


def classify_rain(rain_inches):
    if rain_inches < 0.10:
        return "Low"
    elif rain_inches < 0.25:
        return "Moderate"
    elif rain_inches < 0.50:
        return "High"
    elif rain_inches <= 1.00:
        return "Severe"
    else:
        return "No Travel"


def classify_snow(snow_inches):
    if snow_inches < 0.5:
        return "Low"
    elif snow_inches < 1.0:
        return "Moderate"
    elif snow_inches < 2.0:
        return "High"
    elif snow_inches <= 3.0:
        return "Severe"
    else:
        return "No Travel"


def calculate_checkpoint_risk(weather, load_weight_lbs):
    """
    Calculate weather risk and apply truck load restrictions.

    Snowfall is converted from centimetres to inches.
    """

    wind = weather["wind_speed_mph"]
    rain = weather["rain_inches"]

    # Convert hourly snowfall from cm to inches.
    snow = weather["snowfall_cm"] * 0.3937007874

    wind_risk = classify_wind(wind)
    rain_risk = classify_rain(rain)
    snow_risk = classify_snow(snow)

    # Overall weather risk is the highest individual risk.
    risks = [wind_risk, rain_risk, snow_risk]

    overall_risk = max(
        risks,
        key=lambda risk: RISK_ORDER[risk]
    )

    # Apply additional load restrictions.
    if wind >= 55:
        overall_risk = "No Travel"

    elif 45 <= wind < 55 and load_weight_lbs > 30000:
        overall_risk = "No Travel"

    elif 35 <= wind < 45 and load_weight_lbs > 40000:
        overall_risk = "Severe"

    return {
        "wind_risk": wind_risk,
        "rain_risk": rain_risk,
        "snow_risk": snow_risk,
        "overall_risk": overall_risk
    }
