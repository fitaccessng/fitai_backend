from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_password_reset_token,
    decode_password_reset_token,
    get_password_hash,
    verify_password,
)
from app.models.user import Profile, User, UserWellness
from app.schemas.auth import (
    ForgotPasswordRequest,
    ForgotPasswordResponse,
    LoginRequest,
    MessageResponse,
    ResetPasswordRequest,
    TokenResponse,
    UserCreate,
)
from app.schemas.profile import ProfileResponse
from app.utils.email import send_email

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: UserCreate, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    existing_user = await db.scalar(select(User).where(User.email == payload.email))
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=payload.email,
        full_name=payload.full_name,
        password_hash=get_password_hash(payload.password),
    )
    profile = Profile(user=user)
    wellness = UserWellness(user=user)
    db.add_all([user, profile, wellness])
    await db.commit()
    user = await db.scalar(
        select(User)
        .options(selectinload(User.profile))
        .where(User.email == payload.email)
    )
    if not user or not user.profile:
        raise HTTPException(status_code=500, detail="Unable to load created user profile")
    token = create_access_token(str(user.id))
    return TokenResponse(access_token=token, user=ProfileResponse.from_orm_bundle(user, user.profile))


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    user = await db.scalar(select(User).options(selectinload(User.profile)).where(User.email == payload.email))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token(str(user.id))
    return TokenResponse(access_token=token, user=ProfileResponse.from_orm_bundle(user, user.profile))


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
async def forgot_password(
    payload: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db),
) -> ForgotPasswordResponse:
    message = "If an account exists for this email, password reset instructions have been prepared."
    user = await db.scalar(select(User).where(User.email == payload.email))
    if not user:
        return ForgotPasswordResponse(message=message)

    reset_token = create_password_reset_token(str(user.id))

    if settings.smtp_enabled:
        reset_link = f"{settings.frontend_url.rstrip('/')}/auth?resetToken={reset_token}"
        body = (
            f"Hi {user.full_name},\n\n"
            "We received a request to reset your PulsePilot password.\n"
            f"Use this link to continue: {reset_link}\n\n"
            f"This link expires in {settings.reset_token_expire_minutes} minutes.\n"
            "If you did not request this, you can ignore this email."
        )
        try:
            await send_email(user.email, "Reset your PulsePilot password", body)
            return ForgotPasswordResponse(message=message)
        except Exception:
            if settings.app_env == "production":
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Unable to send reset email right now",
                )

    if settings.app_env != "production":
        return ForgotPasswordResponse(
            message=f"{message} SMTP is not configured, so the reset token is included for local testing.",
            reset_token=reset_token,
        )

    return ForgotPasswordResponse(message=message)


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(
    payload: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    token_payload = decode_password_reset_token(payload.token)
    user_id = token_payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid reset token")

    user = await db.get(User, int(user_id))
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.password_hash = get_password_hash(payload.password)
    await db.commit()

    return MessageResponse(message="Password updated successfully. You can now sign in.")
