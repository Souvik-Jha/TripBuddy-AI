
import uuid

from sqlalchemy import String, DateTime, func,Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from database.database import Base


class Destination(Base):
    __tablename__ = "destination_detail"

    id: Mapped[uuid.UUID] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
    )

    state: Mapped[str ] = mapped_column(
        String(100),
         nullable=True
    )

    category: Mapped[str ] = mapped_column(
        String(255),
         nullable=True
    )

    accommodation_per_night: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    travel_cost_per_person: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    daily_food_cost_per_person: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
