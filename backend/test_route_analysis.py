
from api.route_analysis_service import analyze_routes

sample_routes = [
    {
        "route_id": 1,
        "duration_hours": 7,
        "checkpoints": [
            {"distance_miles": 0, "risk": {"overall_risk": "Low"}},
            {"distance_miles": 25, "risk": {"overall_risk": "High"}},
            {"distance_miles": 50, "risk": {"overall_risk": "Low"}},
            {"distance_miles": 75, "risk": {"overall_risk": "Low"}}
        ]
    },
    {
        "route_id": 2,
        "duration_hours": 8,
        "checkpoints": [
            {"distance_miles": 0, "risk": {"overall_risk": "Low"}},
            {"distance_miles": 25, "risk": {"overall_risk": "Low"}},
            {"distance_miles": 50, "risk": {"overall_risk": "Low"}},
            {"distance_miles": 75, "risk": {"overall_risk": "Low"}}
        ]
    }
]

result = analyze_routes(sample_routes)

print("ROUTE ANALYSIS RESULT")
print(result)
