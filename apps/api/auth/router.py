from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from apps.api.auth import service
from apps.api.auth.deps import get_current_user
from apps.api.auth.schemas import (
    ChangePasswordRequest,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UpdateProfileRequest,
    UserProfileResponse,
    UserResponse,
)
from apps.api.db.base import get_session
from apps.api.db.models.user import User

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(body: RegisterRequest, session: AsyncSession = Depends(get_session)):
    user = await service.register_user(session, body.email, body.password)
    await session.commit()
    return UserResponse(id=user.id, email=user.email)


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, session: AsyncSession = Depends(get_session)):
    access, refresh = await service.login_user(session, body.email, body.password)
    return TokenResponse(access_token=access, refresh_token=refresh)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(body: RefreshRequest, session: AsyncSession = Depends(get_session)):
    access, new_refresh = await service.refresh_tokens(session, body.refresh_token)
    return TokenResponse(access_token=access, refresh_token=new_refresh)


@router.get("/me", response_model=UserProfileResponse)
async def me(
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return service.profile_response(user)


@router.patch("/me", response_model=UserProfileResponse)
async def update_me(
    body: UpdateProfileRequest,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    updated = await service.update_profile(
        session,
        user,
        body.nickname,
        body.bio,
        body.avatar_preset,
        body.avatar_color,
    )
    await session.commit()
    return service.profile_response(updated)


@router.post("/change-password")
async def change_password(
    body: ChangePasswordRequest,
    session: AsyncSession = Depends(get_session),
    user: User = Depends(get_current_user),
):
    await service.change_password(session, user, body.old_password, body.new_password)
    await session.commit()
    return {"updated": True}
