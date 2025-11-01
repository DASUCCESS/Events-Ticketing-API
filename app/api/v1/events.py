from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.schemas.event import EventCreate, EventOut
from app.services.events_service import (
    create_event,
    list_events,
    events_nearby,
)

router = APIRouter(
    prefix="/events",
    tags=["events"],
)


@router.post("/", response_model=EventOut, status_code=201)
async def create_event_endpoint(
    data: EventCreate,
    db: AsyncSession = Depends(get_db),
):
    return await create_event(db, data)


@router.get("/", response_model=List[EventOut])
async def list_events_endpoint(
    db: AsyncSession = Depends(get_db),
):
    return await list_events(db)


@router.get("/nearby", response_model=List[EventOut])
async def nearby_events_endpoint(
    lat: float = Query(..., description="User latitude"),
    lon: float = Query(..., description="User longitude"),
    radius_m: int = Query(5000, description="Radius in meters"),
    db: AsyncSession = Depends(get_db),
):
    return await events_nearby(db, lat=lat, lon=lon, radius_m=radius_m)
