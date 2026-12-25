
from typing import Literal

from langchain.tools import tool

from database.database import SessionLocal
from services.trip_service import estimate_trip_cost
from database.repository import (get_data,get_destination)


@tool
def estimate_trip_cost_tool(
    place: str,
    people: int,
    nights: int,
    budget: float | None = None,
    budget_type: Literal["total", "per_person"] | None = None,
) -> dict:
    """Estimate the cost of a trip to a destination.

    Use this tool when a user wants to calculate trip expenses.

    Args:
        place: Destination name, such as Goa or Manali.
        people: Number of travellers.
        nights: Number of nights.
        budget: Optional budget amount.
        budget_type: Whether budget is total or per_person.
    """

    try:
        with SessionLocal() as db:
            return estimate_trip_cost(
                place=place,
                people=people,
                nights=nights,
                db=db,
                budget=budget,
                budget_type=budget_type,
            )

    except (LookupError, ValueError) as exc:
        return {"error": str(exc)}


@tool
def get_destination_details(
    place: str,
) -> dict:
    """get all the details of a destination

    Use this tool when pricing, costs, type is required.

    Args:
        place: Destination name, such as Goa or Manali.
    """

    try:
        with SessionLocal() as db:
            destination = get_data(place, db)

        if destination is None:
            return {"error": f"Destination '{place}' not found."}

        return {
            "name": destination.name,
            "state": destination.state,
            "category": destination.category,
            "accommodation_per_night": destination.accommodation_per_night,
            "travel_cost_per_person": destination.travel_cost_per_person,
            "daily_food_cost_per_person": destination.daily_food_cost_per_person,
        }

    except (LookupError, ValueError) as exc:
        return {"error": str(exc)}



@tool
def list_destinations(category: str | None = None) -> dict:
    """get all the destinations

    Use this tool when listing destinations.
    """

    try:
        with SessionLocal() as db:
            destinations = get_destination(db, category)

        return [
            {
                "name": destination.name,
                "state": destination.state,
                "category": destination.category,
            }
            for destination in destinations
        ]

    except (LookupError, ValueError) as exc:
        return {"error": str(exc)}


def build_trip_tools():
    return [estimate_trip_cost_tool, get_destination_details,list_destinations]
