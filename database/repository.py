from database.models.destination import Destination
from sqlalchemy import func, select
from sqlalchemy.orm import Session



def get_data(
    destination: str,
    db: Session ,
):
    statement = (
        select(
            Destination
        ).where(
            func.lower(Destination.name) == destination.strip().lower()
        )
    )
    result = db.execute(statement).scalar_one_or_none()
    return result

def get_destination(db: Session,category: str | None = None,):
    statement = select(Destination)
    if category:
        statement = statement.where(
            func.lower(Destination.category).contains(category.strip().lower())
        )
    result = db.execute(statement).scalars().all()
    return result