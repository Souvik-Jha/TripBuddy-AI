from sqlalchemy.orm.session import Session
from langchain_code.tools import tool
from database.repository import get_data
from services.trip_calculator import trip_cost_tool


@tool
def calculation_tools(place:str, people:int, nights:int ,db:Session ):
    

    record = get_data(place, db)
    if not record:
        print(f"Place {place} not found.")
        return
    tool_result = trip_cost_tool({
        "travel_cost_per_person": record["travel_cost_per_person"],
        "room_price_per_night":   record["accommodation_per_night"],
        "daily_spend_per_person": record["daily_food_cost_per_person"],
        "people":                 people,
        "nights":                 nights,
    })

    return tool_result
