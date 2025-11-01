from app.celery_app import celery_app
from app.core.config import settings

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy import select

from app.models.ticket import Ticket, TicketStatus
from app.models.event import Event

engine = create_async_engine(settings.DATABASE_URL, echo=False, future=True)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


@celery_app.task(name="app.tasks.tickets.expire_ticket")
def expire_ticket_task(ticket_id: int):
    import asyncio
    asyncio.run(_expire_ticket(ticket_id))


async def _expire_ticket(ticket_id: int):
    async with AsyncSessionLocal() as session:
        res = await session.execute(
            select(Ticket).where(Ticket.id == ticket_id)
        )
        ticket = res.scalar_one_or_none()
        if not ticket:
            return
        if ticket.status != TicketStatus.RESERVED:
            return
  
        ticket.status = TicketStatus.EXPIRED

        ev_res = await session.execute(
            select(Event).where(Event.id == ticket.event_id)
        )
        ev = ev_res.scalar_one_or_none()
        if ev and ev.tickets_sold > 0:
            ev.tickets_sold -= 1

        await session.commit()
