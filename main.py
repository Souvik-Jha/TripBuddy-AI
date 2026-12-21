from fastapi import APIRouter, File, HTTPException, UploadFile, Depends, Form, FastAPI

from api.routes import router as document_router

from database.database import get_db
from sqlalchemy.orm import Session

from database.models.destination import Destination

from database.repository import get_data
from api.schemas import DestinationResponse



app = FastAPI(
    title = 'TripBuddy-AI',
    description= "AI Agenet that helps to decide itenary",
    version= '0.1.0'
)

app.include_router(document_router,prefix='/api/v1')


@app.get("/health")
def health_check():
    return {"status":"healthy"}

@app.get("/get_destination_by_name",response_model=DestinationResponse)
def get_destination_by_name(
    destination: str,
    db: Session = Depends(get_db),
):
    result= get_data(destination,db)
    if result is None:
        raise HTTPException(
            status_code=404,
            detail=f"Destination '{destination}' not found"
        )
    return result