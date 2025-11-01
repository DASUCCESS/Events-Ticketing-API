from datetime import datetime
from pydantic import BaseModel
from app.models.ticket import TicketStatus 


class TicketCreate(BaseModel):
    user_id: int
    event_id: int


class TicketPay(BaseModel):
    pass


class TicketOut(BaseModel):
    id: int
    user_id: int
    event_id: int

    status: TicketStatus
    created_at: datetime

    class Config:
        from_attributes = True
