from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException
from typing import List
from app.models.ticket import Ticket, TicketStatus
from app.schemas.ticket import TicketOut
from app.models.event import Event
from app.core.config import settings
from app.celery_app import celery_app
from app.tasks.tickets import expire_ticket_task

async def reserve_ticket(db: AsyncSession, user_id: int, event_id: int) -> Ticket:
    ev_res = await db.execute(select(Event).where(Event.id == event_id))
    ev = ev_res.scalar_one_or_none()
    if not ev:
        raise HTTPException(status_code=404, detail="Event not found")

    if ev.tickets_sold >= ev.total_tickets:
        raise HTTPException(status_code=400, detail="Event sold out")

    ticket = Ticket(
        user_id=user_id,
        event_id=event_id,
        status=TicketStatus.RESERVED,
    )
    db.add(ticket)
    ev.tickets_sold += 1

    await db.commit()
    await db.refresh(ticket)

    expire_ticket_task.apply_async(
        args=[ticket.id],
        countdown=settings.TICKET_EXPIRATION_SECONDS,
    )

    return ticket


async def pay_ticket(db: AsyncSession, ticket_id: int) -> Ticket:
    res = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = res.scalar_one_or_none()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    if ticket.status == TicketStatus.EXPIRED:
        raise HTTPException(status_code=400, detail="Ticket already expired")

    ticket.status = TicketStatus.PAID
    await db.commit()
    await db.refresh(ticket)
    return ticket


async def expire_ticket_now(db: AsyncSession, ticket_id: int):
    res = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
    ticket = res.scalar_one_or_none()
    if not ticket:
        return
    if ticket.status != TicketStatus.RESERVED:
        return

    #This will mark ticket expired
    ticket.status = TicketStatus.EXPIRED

    ev_res = await db.execute(select(Event).where(Event.id == ticket.event_id))
    ev = ev_res.scalar_one_or_none()
    if ev and ev.tickets_sold > 0:
        ev.tickets_sold -= 1

    await db.commit()

async def list_tickets_for_user(db: AsyncSession, user_id: int) -> List[TicketOut]:
    res = await db.execute(
        select(Ticket).where(Ticket.user_id == user_id).order_by(Ticket.created_at.desc())
    )
    tickets = res.scalars().all()
    return [
        TicketOut(
            id=t.id,
            user_id=t.user_id,
            event_id=t.event_id,
            status=t.status,        
            created_at=t.created_at,
        )
        for t in tickets
    ]