
from datetime import datetime, timedelta


def estimate_arrival_time(
    departure,
    checkpoint_distance_miles,
    total_distance_miles,
    duration_hours
):
    """
    Estimate checkpoint arrival using proportional route progress.

    This is an initial approximation assuming average speed
    remains constant throughout the journey.
    """

    departure_time = datetime.fromisoformat(departure)

    if total_distance_miles <= 0:
        raise ValueError("Total route distance must be positive.")

    progress = checkpoint_distance_miles / total_distance_miles

    elapsed_hours = progress * duration_hours

    arrival_time = departure_time + timedelta(hours=elapsed_hours)

    return arrival_time
