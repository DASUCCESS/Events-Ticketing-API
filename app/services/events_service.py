from typing import List, Optional
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from geoalchemy2.shape import from_shape, to_shape
from shapely.geometry import Point

from app.models.event import Event
from app.schemas.event import EventCreate, EventOut


def to_utc(dt: datetime) -> datetime:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def event_to_schema(ev: Event) -> EventOut:
    lat: Optional[float] = None
    lon: Optional[float] = None

    if ev.location is not None:
        point = to_shape(ev.location)
        lon = float(point.x)
        lat = float(point.y)

    return EventOut(
        id=ev.id,
        title=ev.title,
        description=ev.description,
        start_time=ev.start_time,
        end_time=ev.end_time,
        total_tickets=ev.total_tickets,
        tickets_sold=ev.tickets_sold,
        address=ev.address,
        latitude=lat,
        longitude=lon,
    )


async def create_event(db: AsyncSession, data: EventCreate) -> EventOut:
    ev = Event(
        title=data.title,
        description=data.description,
        start_time=to_utc(data.start_time),
        end_time=to_utc(data.end_time),
        total_tickets=data.total_tickets,
        tickets_sold=0,
        address=data.address,
    )

    # This will save geography point if provided
    if data.latitude is not None and data.longitude is not None:
        point = Point(data.longitude, data.latitude) 
        ev.location = from_shape(point, srid=4326)

    db.add(ev)
    await db.commit()
    await db.refresh(ev)

    return event_to_schema(ev)


async def list_events(db: AsyncSession) -> List[EventOut]:
    res = await db.execute(select(Event))
    events = res.scalars().all()
    return [event_to_schema(ev) for ev in events]


async def events_nearby(
    db: AsyncSession,
    lat: float,
    lon: float,
    radius_m: int = 5000,
) -> List[EventOut]:
    point_wkt = f"SRID=4326;POINT({lon} {lat})"

    q = (
        select(Event)
        .where(
            func.ST_DWithin(
                Event.location,
                func.ST_GeogFromText(point_wkt),
                radius_m,
            )
        )
        .order_by(
            func.ST_Distance(
                Event.location,
                func.ST_GeogFromText(point_wkt),
            )
        )
    )

    res = await db.execute(q)
    events = res.scalars().all()
    return [event_to_schema(ev) for ev in events]
