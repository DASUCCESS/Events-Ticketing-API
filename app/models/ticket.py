from datetime import datetime, timezone
from sqlalchemy import Column, Integer, Enum, DateTime, ForeignKey
from sqlalchemy.orm import relationship
import enum

from app.models.base_class import Base


class TicketStatus(str, enum.Enum):
    RESERVED = "reserved"
    PAID = "paid"
    EXPIRED = "expired"


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    status = Column(Enum(TicketStatus), nullable=False, default=TicketStatus.RESERVED)
    created_at = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))

    user = relationship("User")
    event = relationship("Event", back_populates="tickets")
