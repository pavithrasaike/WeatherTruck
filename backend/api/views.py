
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
import requests

from api.route_weather_service import get_route_weather
from api.route_analysis_service import analyze_routes


@api_view(['GET'])
def health_check(request):
    return Response({
        "status": "success",
        "message": "Weather Truck Routing API is working!"
    })


@api_view(['POST'])
def create_route_request(request):
    print("DEBUG: POST request reached create_route_request")
    print("DEBUG: Request data:", request.data)

    origin = request.data.get("origin")
    destination = request.data.get("destination")
    departure = request.data.get("departure")
    load_weight = request.data.get("loadWeight")

    if not all([origin, destination, departure, load_weight]):
        return Response({
            "status": "error",
            "message": "Please provide all required fields."
        }, status=status.HTTP_400_BAD_REQUEST)

    try:
        load_weight = float(load_weight)

        if load_weight <= 0:
            return Response({
                "status": "error",
                "message": "Load weight must be greater than zero."
            }, status=status.HTTP_400_BAD_REQUEST)
        print("DEBUG: Starting route weather service")

        routes = get_route_weather(
            origin=origin,
            destination=destination,
            departure=departure,
            load_weight_lbs=load_weight,
            interval_miles=25
        )

        analysis = analyze_routes(routes)

        return Response({
            "status": "success",
            "message": "Routes generated successfully!",
            "data": {
                "origin": origin,
                "destination": destination,
                "departure": departure,
                "loadWeight": load_weight,
                "routes": analysis["route_summaries"],
                "recommended_route_id": analysis["recommended_route_id"],
                "route_details": routes
            }
        })

    except ValueError as error:
        return Response({
            "status": "error",
            "message": str(error)
        }, status=status.HTTP_400_BAD_REQUEST)

    
    except requests.RequestException as error:
        print("External API error:", type(error).__name__)
        print("Failed API URL:", error.response.url if error.response else "Unknown")

        if error.response is not None:
            print("API status:", error.response.status_code)
            print("API response:", error.response.text[:1000])

        return Response({
            "status": "error",
            "message": "External API request failed. Check backend terminal."
        }, status=status.HTTP_502_BAD_GATEWAY)

