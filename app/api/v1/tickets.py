from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.schemas.ticket import TicketCreate, TicketOut
from app.services.tickets_service import (
    reserve_ticket,
    pay_ticket,
    list_tickets_for_user,
)

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("/", response_model=TicketOut, status_code=201)
async def reserve_ticket_endpoint(
    data: TicketCreate,
    db: AsyncSession = Depends(get_db),
):
    return await reserve_ticket(db, data.user_id, data.event_id)


@router.post("/{ticket_id}/pay", response_model=TicketOut)
async def pay_ticket_endpoint(
    ticket_id: int,
    db: AsyncSession = Depends(get_db),
):
    return await pay_ticket(db, ticket_id)


@router.get("/", response_model=List[TicketOut])
async def list_user_tickets_endpoint(
    user_id: int = Query(..., description="User ID to fetch ticket history for"),
    db: AsyncSession = Depends(get_db),
):
    return await list_tickets_for_user(db, user_id)
