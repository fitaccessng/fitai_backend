from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.profile import ProfileResponse, ProfileUpdate
from app.services.profile_service import update_profile

router = APIRouter()


@router.get("/profile", response_model=ProfileResponse)
async def get_profile(current_user: User = Depends(get_current_user)) -> ProfileResponse:
    return ProfileResponse.from_orm_bundle(current_user, current_user.profile)


@router.put("/profile", response_model=ProfileResponse)
async def put_profile(
    payload: ProfileUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ProfileResponse:
    await update_profile(db, current_user, payload)
    user = await db.scalar(
        select(User)
        .options(selectinload(User.profile))
        .where(User.id == current_user.id)
    )
    if not user or not user.profile:
        raise HTTPException(status_code=500, detail="Unable to load updated profile")
    return ProfileResponse.from_orm_bundle(user, user.profile)
