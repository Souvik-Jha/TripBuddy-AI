from pydantic import BaseModel, ConfigDict


class DestinationResponse(BaseModel):
    id: int
    name: str
    state: str | None
    category: str | None
    accommodation_per_night: int
    travel_cost_per_person: int
    daily_food_cost_per_person: int

    model_config = ConfigDict(from_attributes=True)