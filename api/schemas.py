from pydantic import BaseModel, ConfigDict
from pydantic import BaseModel
from typing import Literal


class TripCostResponse(BaseModel):
    rooms_needed: int
    accommodation_total: float
    travel_total: float
    food_total: float
    total_cost: float
    cost_per_person: float
    over_budget: bool | None


class TripCostRequest(BaseModel):
    place: str
    people: int
    nights: int
    budget: float | None = None
    budget_type: Literal["total", "per_person"] | None = None
class DestinationResponse(BaseModel):
    id: int
    name: str
    state: str | None
    category: str | None
    accommodation_per_night: int
    travel_cost_per_person: int
    daily_food_cost_per_person: int

    model_config = ConfigDict(from_attributes=True)