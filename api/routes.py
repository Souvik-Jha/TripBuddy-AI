
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.database import get_db
from tools.calculation_tools import estimate_trip_cost
from api.schemas import TripCostRequest, TripCostResponse

router = APIRouter(tags=["Trip Calculator"])


@router.post(
    "/trip-cost",
    response_model=TripCostResponse
)
def calculate_trip_cost_api(
    request: TripCostRequest,
    db: Session = Depends(get_db),
):
    try:
        return estimate_trip_cost(
            place=request.place,
            people=request.people,
            nights=request.nights,
            db=db,
            budget=request.budget,
            budget_type=request.budget_type,
        )

    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
