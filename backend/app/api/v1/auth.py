"""Auth endpoints — register, verify-otp, refresh, me."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.auth import (
    OTPSentResponse,
    OTPVerifyRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
)
from app.schemas.user import UserResponse
from app.services.auth_service import AuthError, AuthService

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register",
    response_model=OTPSentResponse,
    status_code=status.HTTP_201_CREATED,
    summary="GSM ile kayıt / OTP gönder",
)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """
    GSM numarası ile kayıt başlatır veya mevcut kullanıcı için OTP gönderir.
    Case 7.1 — SMS OTP simülasyonu, kod sabit: 1234.
    """
    service = AuthService(db)
    _, otp = await service.register_or_resend_otp(
        payload.phone_number, payload.full_name, payload.email
    )
    return OTPSentResponse(
        phone_number=payload.phone_number,
        debug_otp=otp,  # production'da bu alan kaldırılacak
    )


@router.post(
    "/verify-otp",
    response_model=TokenResponse,
    summary="OTP doğrula → JWT (access + refresh) dön",
)
async def verify_otp(payload: OTPVerifyRequest, db: AsyncSession = Depends(get_db)):
    try:
        access, refresh = await AuthService(db).verify_otp(payload.phone_number, payload.code)
    except AuthError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))
    return TokenResponse(access_token=access, refresh_token=refresh)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh token ile yeni access token al",
)
async def refresh(payload: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    try:
        access = await AuthService(db).refresh_access_token(payload.refresh_token)
    except AuthError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))
    return TokenResponse(access_token=access, refresh_token=payload.refresh_token)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Giriş yapmış kullanıcının bilgilerini al",
)
async def me(current_user: User = Depends(get_current_user)):
    """Sadece geçerli JWT access token ile erişilebilir."""
    return current_user