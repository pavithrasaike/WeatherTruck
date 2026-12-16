
from api.risk_service import RISK_ORDER


def analyze_routes(routes):
    risk_summaries = []

    for route in routes:
        miles_by_risk = {
            "Low": 0,
            "Moderate": 0,
            "High": 0,
            "Severe": 0,
            "No Travel": 0
        }

        checkpoints = route["checkpoints"]

        # Assign each checkpoint's risk to the road segment
        # between that checkpoint and the next checkpoint.
        for index in range(len(checkpoints) - 1):
            current = checkpoints[index]
            next_checkpoint = checkpoints[index + 1]

            segment_miles = (
                next_checkpoint["distance_miles"]
                - current["distance_miles"]
            )

            risk = current["risk"]["overall_risk"]

            miles_by_risk[risk] += segment_miles

        total_miles = sum(miles_by_risk.values())

        weighted_risk = sum(
            miles * RISK_ORDER[risk]
            for risk, miles in miles_by_risk.items()
        )

        average_risk = (
            weighted_risk / total_miles
            if total_miles > 0 else 0
        )

        summary = {
            "route_id": route["route_id"],
            "miles_by_risk": {
                risk: round(miles, 2)
                for risk, miles in miles_by_risk.items()
            },
            "average_risk_score": round(average_risk, 2),
            "total_miles": round(total_miles, 2),
            "duration_hours": route["duration_hours"],
            "has_no_travel": miles_by_risk["No Travel"] > 0
        }

        risk_summaries.append(summary)

    # Routes with No Travel segments cannot be recommended.
    eligible_routes = [
        route for route in risk_summaries
        if not route["has_no_travel"]
    ]

    recommended_route_id = None

    if eligible_routes:
        recommended = min(
            eligible_routes,
            key=lambda route: (
                route["miles_by_risk"]["Severe"],
                route["miles_by_risk"]["High"],
                route["average_risk_score"],
                route["duration_hours"]
            )
        )

        recommended_route_id = recommended["route_id"]

    return {
        "route_summaries": risk_summaries,
        "recommended_route_id": recommended_route_id
    }
