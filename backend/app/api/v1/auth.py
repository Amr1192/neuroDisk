from typing import Optional

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas import (
    ForgotPasswordRequest,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    ResetPasswordRequest,
    ResponseBase,
    TokenResponse,
    UserResponse,
    VerifyEmailRequest,
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=ResponseBase[UserResponse], status_code=201)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    user, _token = await service.register(body.email, body.password, body.full_name)
    user = await service.user_repo.get_with_role(user.id)
    return ResponseBase(
        data=UserResponse.model_validate(user),
        message="Registration successful. Please verify your email.",
    )


@router.post("/login", response_model=ResponseBase[TokenResponse])
async def login(body: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    ip = request.client.host if request.client else None
    ua = request.headers.get("user-agent")
    access, refresh, user = await service.login(body.email, body.password, ua, ip)
    return ResponseBase(
        data=TokenResponse(access_token=access, refresh_token=refresh),
    )


@router.post("/refresh", response_model=ResponseBase[TokenResponse])
async def refresh(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    access, refresh = await service.refresh_tokens(body.refresh_token)
    return ResponseBase(data=TokenResponse(access_token=access, refresh_token=refresh))


@router.post("/logout", response_model=ResponseBase)
async def logout(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    await service.logout(body.refresh_token)
    return ResponseBase(message="Logged out successfully")


@router.post("/forgot-password", response_model=ResponseBase)
async def forgot_password(body: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    await service.forgot_password(body.email)
    return ResponseBase(message="If the email exists, a reset link has been sent")


@router.post("/reset-password", response_model=ResponseBase)
async def reset_password(body: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    await service.reset_password(body.token, body.password)
    return ResponseBase(message="Password reset successful")


@router.post("/verify-email", response_model=ResponseBase)
async def verify_email(body: VerifyEmailRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    await service.verify_email(body.token)
    return ResponseBase(message="Email verified successfully")


@router.get("/me", response_model=ResponseBase[UserResponse])
async def get_me(current_user: User = Depends(get_current_user)):
    return ResponseBase(data=UserResponse.model_validate(current_user))
