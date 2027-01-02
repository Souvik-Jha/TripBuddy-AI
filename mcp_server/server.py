from mcp.server.fastmcp import FastMCP
from pydantic import Field
import json

# mcp = FastMCP("Trip Buddy Server", log_level="WARNING")
mcp = FastMCP(
    "Trip Buddy Server",
    log_level="WARNING",
    host="127.0.0.1",
    port=8000,
)

from typing import Literal

from database.database import SessionLocal
from services.trip_service import estimate_trip_cost
from database.repository import (get_data,get_destination)

@mcp.tool()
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


@mcp.tool()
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



@mcp.tool()
def list_destinations(category: str | None = None) -> dict:
    """get all the destinations

    Use this tool when listing destinations.
    """

    try:
        with SessionLocal() as db:
            destinations = get_destination(db, category)

            return {
                "destinations": [
                    {
                        "name": destination.name,
                        "state": destination.state,
                        "category": destination.category,
                    }
                    for destination in destinations
                ]
            }

    except (LookupError, ValueError) as exc:
        return {"error": str(exc)}



@mcp.tool()
def compare_destination_cost(
    destinations: list[str],
    people: int,
    nights: int,
) -> dict:
    """Compare the cost of a trip for different destinations.

    Use this tool when a user wants to compare trip expenses.

    Args:
        destinations: List of destination names, such as Goa or Manali.
        people: Number of travellers.
        nights: Number of nights.
    """

    if not destinations or len(destinations)<2:
        return {
            "error": "At least two available destinations are required for comparison.",
            "available_destinations": [],
            "unavailable_destinations": destinations
        } 

    if people <= 0 or nights <= 0:
        return {"error": "People and nights must be greater than zero."}

    # Remove whitespace and duplicate destination names.
    destinations = list(dict.fromkeys(
        destination.strip()
        for destination in destinations
        if destination and destination.strip()
    ))

    if len(destinations) < 2:
        return {
        "error": "At least two available destinations are required for comparison.",
        "available_destinations": results,
        "unavailable_destinations": unavailable
    }
    try:
        with SessionLocal() as db:

            results = []
            unavailable = []

            for destination in destinations:
                try: 
                    result = estimate_trip_cost(place=destination,
                        people=people,
                        nights=nights,
                        db=db,)
                    results.append({"destination": destination, **result})

                except LookupError:
                    unavailable.append(destination)
            
            cheapest = min(results, key=lambda x: x["total_cost"])
            most_expensive = max(results, key=lambda x: x["total_cost"])
            total_difference = (
                most_expensive["total_cost"] - cheapest["total_cost"]
            )

            per_person_difference = (
                most_expensive["cost_per_person"] - cheapest["cost_per_person"]
            )

            average_cost = round(
                sum(x["total_cost"] for x in results) / len(results)
            )


            # Compare results here
            return {
            "people": people,
            "nights": nights,
            "destinations": results,
            "cheapest_destination": cheapest["destination"],
            "most_expensive_destination": most_expensive["destination"],
            "total_cost_difference": total_difference,
            "per_person_difference": round(per_person_difference, 2),
            "average_total_cost": average_cost,
            "unavailable_destinations": unavailable,
        }

    except ValueError as exc:
        return {"error": str(exc)}


@mcp.resource("travel://pricing-rules", mime_type="application/json")
def get_travel_policies() -> str:
    """TripBuddy pricing rules and calculation assumptions."""

    pricing_rules = {
        "currency": "INR",
        "people_per_room": 2,
        "accommodation_pricing": "per_room_per_night",
        "travel_pricing": "round_trip_per_person",
        "food_pricing": "per_person_per_night",
        "pricing_type": "estimated",
        "live_booking_prices": False,
    }

    return json.dumps(pricing_rules, indent=2)



@mcp.prompt()
def plan_trip(
    place: str,
    people: str,
    nights: str,
    budget_per_person: str
) -> str:
    """Generate a reusable trip-planning prompt."""

    return (
        f"We are {people} friends with "
        f"₹{budget_per_person} each. "
        f"Can we do {place} for {nights} nights? "
        "Give the cost per person, say whether it fits "
        "our budget, and add 2 useful tips."
    )


# if __name__ == "__main__":
#     mcp.run(transport="stdio") 
if __name__ == "__main__":
    mcp.run(transport="streamable-http")