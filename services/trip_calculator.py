
import math


def calculate_trip_cost(
    travel_cost_per_person: float,
    room_price_per_night: float,
    daily_spend_per_person: float,
    people: int,
    nights: int,
    budget: float | None = None,
    budget_type: str | None = None,
) -> dict:

    if people <= 0:
        raise ValueError("People must be greater than zero")

    if nights <= 0:
        raise ValueError("Nights must be greater than zero")

    if budget is not None:
        if budget <= 0:
            raise ValueError("Budget must be greater than zero")

        if budget_type not in ("total", "per_person"):
            raise ValueError("budget_type must be total or per_person")

    rooms_needed = math.ceil(people / 2)

    accommodation_total = (
        rooms_needed * room_price_per_night * nights
    )

    travel_total = travel_cost_per_person * people

    food_total = daily_spend_per_person * people * nights

    total_cost = accommodation_total + travel_total + food_total

    cost_per_person = round(total_cost / people, 2)

    over_budget = None

    if budget is not None:
        if budget_type == "total":
            over_budget = total_cost > budget
        else:
            over_budget = cost_per_person > budget

    return {
        "rooms_needed": rooms_needed,
        "accommodation_total": accommodation_total,
        "travel_total": travel_total,
        "food_total": food_total,
        "total_cost": total_cost,
        "cost_per_person": cost_per_person,
        "over_budget": over_budget,
    }
