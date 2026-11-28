"""Auth service — register, OTP verify, refresh business logic."""
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import TokenType, create_token, create_token_pair, decode_token
from app.models.user import User
from app.repositories.user_repository import UserRepository


class AuthError(Exception):
    """Auth-related business logic errors."""


class AuthService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.users = UserRepository(session)

    async def register_or_resend_otp(
        self,
        phone_number: str,
        full_name: str,
        email: str | None,
    ) -> tuple[User, str]:
        """
        Kullanıcı yoksa oluşturur, varsa dokunmaz.
        Her iki durumda da OTP gönderildi sayılır (mock: 1234).
        Returns: (user, otp_code)
        """
        user = await self.users.get_by_phone(phone_number)
        if user is None:
            user = await self.users.create(phone_number, full_name, email)
            await self.session.commit()

        # Case 11.2 — sabit mock OTP
        return user, settings.otp_mock_code

    async def verify_otp(self, phone_number: str, code: str) -> tuple[str, str]:
        """OTP'yi doğrular, access + refresh token döner."""
        if code != settings.otp_mock_code:
            raise AuthError("Invalid OTP code")

        user = await self.users.get_by_phone(phone_number)
        if user is None:
            raise AuthError("User not found — please register first")
        if not user.is_active:
            raise AuthError("User account is disabled")

        access, refresh = create_token_pair(user.id)
        return access, refresh

    async def refresh_access_token(self, refresh_token: str) -> str:
        """Refresh token'dan yeni access token üret."""
        try:
            user_id = decode_token(refresh_token, expected_type=TokenType.REFRESH)
        except Exception as e:
            raise AuthError(f"Invalid refresh token: {e}") from e

        user = await self.users.get_by_id(user_id)
        if user is None or not user.is_active:
            raise AuthError("User not found or inactive")

        return create_token(user.id, TokenType.ACCESS)