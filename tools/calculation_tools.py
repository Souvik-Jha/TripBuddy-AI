
from sqlalchemy.orm import Session

from database.repository import get_data
from services.trip_calculator import calculate_trip_cost


def estimate_trip_cost(
    place: str,
    people: int,
    nights: int,
    db: Session,
    budget: float | None = None,
    budget_type: str | None = None,
) -> dict:

    record = get_data(place, db)

    if record is None:
        raise LookupError(f"Destination '{place}' not found")

    return calculate_trip_cost(
        travel_cost_per_person=record.travel_cost_per_person,
        room_price_per_night=record.accommodation_per_night,
        daily_spend_per_person=record.daily_food_cost_per_person,
        people=people,
        nights=nights,
        budget=budget,
        budget_type=budget_type,
    )
