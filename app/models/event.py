from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import relationship
from geoalchemy2 import Geography

from app.models.base_class import Base


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)

    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)

    total_tickets = Column(Integer, nullable=False, default=0)
    tickets_sold = Column(Integer, nullable=False, default=0)

    address = Column(String(255), nullable=True)

    location = Column(
        Geography(geometry_type="POINT", srid=4326),
        nullable=True,
    )

    tickets = relationship("Ticket", back_populates="event")
