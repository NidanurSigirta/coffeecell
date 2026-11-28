"""User repository — database access layer for User model."""
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepository:
    """User CRUD işlemleri. Business logic burada DEĞİL."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, user_id: UUID) -> User | None:
        result = await self.session.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_by_phone(self, phone_number: str) -> User | None:
        result = await self.session.execute(
            select(User).where(User.phone_number == phone_number)
        )
        return result.scalar_one_or_none()

    async def create(self, phone_number: str, full_name: str, email: str | None = None) -> User:
        user = User(
            phone_number=phone_number,
            full_name=full_name,
            email=email,
        )
        self.session.add(user)
        await self.session.flush()   # ID atansın, henüz commit etme
        await self.session.refresh(user)
        return user