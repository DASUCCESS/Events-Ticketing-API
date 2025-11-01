from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.schemas.user import UserCreate, UserOut, UserUpdate
from app.services.users_service import (
    create_user,
    list_users,
    get_user,
    update_user,
)

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", response_model=UserOut, status_code=201)
async def create_user_endpoint(
    data: UserCreate,
    db: AsyncSession = Depends(get_db),
):
    return await create_user(db, data)


@router.get("/", response_model=List[UserOut])
async def list_users_endpoint(
    db: AsyncSession = Depends(get_db),
):
    return await list_users(db)


@router.get("/{user_id}", response_model=UserOut)
async def get_user_endpoint(
    user_id: int,
    db: AsyncSession = Depends(get_db),
):
    return await get_user(db, user_id)


@router.patch("/{user_id}", response_model=UserOut)
async def update_user_endpoint(
    user_id: int,
    data: UserUpdate,
    db: AsyncSession = Depends(get_db),
):
    return await update_user(db, user_id, data)
