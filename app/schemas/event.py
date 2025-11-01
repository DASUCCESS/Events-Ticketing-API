from datetime import datetime
from pydantic import BaseModel, Field, model_validator
from typing import Optional


class EventBase(BaseModel):
    title: str
    description: Optional[str] = None
    start_time: datetime
    end_time: datetime
    total_tickets: int = Field(ge=0)
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    @model_validator(mode="after")
    def check_coords(self):
        if self.latitude is not None and not (-90 <= self.latitude <= 90):
            raise ValueError("latitude must be between -90 and 90")
        if self.longitude is not None and not (-180 <= self.longitude <= 180):
            raise ValueError("longitude must be between -180 and 180")
        return self


class EventCreate(EventBase):
    pass


class EventOut(EventBase):
    id: int
    tickets_sold: int

    class Config:
        from_attributes = True
