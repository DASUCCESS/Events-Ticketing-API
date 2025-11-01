from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.api.deps import get_db
from app.schemas.event import EventOut
from app.services.events_service import events_nearby
from app.services.users_service import get_user

router = APIRouter(prefix="/for-you", tags=["recommendations"])


@router.get("/", response_model=List[EventOut])
async def for_you_endpoint(
    lat: Optional[float] = Query(None, description="Latitude"),
    lon: Optional[float] = Query(None, description="Longitude"),
    user_id: Optional[int] = Query(None, description="If provided, use user's saved location"),
    radius_m: int = Query(5000, description="Radius in meters"),
    db: AsyncSession = Depends(get_db),
):
    if lat is not None and lon is not None:
        events = await events_nearby(db, lat, lon, radius_m)
        return events

    if user_id is not None:
        user = await get_user(db, user_id)
        if user.latitude is None or user.longitude is None:
            raise HTTPException(status_code=400, detail="User has no saved location")
        events = await events_nearby(db, user.latitude, user.longitude, radius_m)
        return events

    raise HTTPException(status_code=400, detail="Provide either (lat, lon) or user_id")
