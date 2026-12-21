import math


def trip_cost_tool(travel_cost_per_person: float, room_price_per_night: float,
                   daily_spend_per_person: float, people: int, nights: int) -> dict:
    """Compute rooms needed, stay share, food & fun, and total cost per person with exact arithmetic."""
    rooms_needed = math.ceil(people / 2)
    stay_share = round(rooms_needed * room_price_per_night * nights / people, 2)
    food_and_fun = round(daily_spend_per_person * nights, 2)
    total = round(travel_cost_per_person + stay_share + food_and_fun, 2)
    return {"rooms_needed": rooms_needed, "stay_share": stay_share,
            "food_and_fun": food_and_fun, "total_per_person": total}