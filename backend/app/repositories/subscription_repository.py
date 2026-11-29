"""Subscription repository — DB access layer."""
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.subscription import Subscription, SubscriptionStatus


class SubscriptionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_active_by_user(self, user_id: UUID) -> Subscription | None:
        """Kullanıcının aktif aboneliğini getir (yoksa None)."""
        result = await self.session.execute(
            select(Subscription).where(
                Subscription.user_id == user_id,
                Subscription.status == SubscriptionStatus.ACTIVE,
            )
        )
        return result.scalar_one_or_none()

    async def get_by_id(self, subscription_id: UUID) -> Subscription | None:
        result = await self.session.execute(
            select(Subscription).where(Subscription.id == subscription_id)
        )
        return result.scalar_one_or_none()

    def add(self, subscription: Subscription) -> None:
        """Yeni abonelik ekle (henüz commit yok)."""
        self.session.add(subscription)