"""Subscription service — business logic + mock payment."""
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import (
    MOCK_PAYMENT_FAILURE_CARD,
    MOCK_PAYMENT_SUCCESS_CARD,
    PLAN_DETAILS,
)
from app.models.subscription import (
    PlanType,
    Subscription,
    SubscriptionStatus,
)
from app.repositories.subscription_repository import SubscriptionRepository
from app.schemas.subscription import PaymentResult, PlanInfo


class SubscriptionError(Exception):
    """Business logic errors for subscriptions."""


class PaymentFailedError(SubscriptionError):
    """Mock payment başarısız oldu."""


class SubscriptionService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.subs = SubscriptionRepository(session)

    # ---------- Plans ----------

    @staticmethod
    def list_plans() -> list[PlanInfo]:
        """3 paketi döndürür — statik veri."""
        return [
            PlanInfo(type=plan_type, **details)
            for plan_type, details in PLAN_DETAILS.items()
        ]

    # ---------- Mock Payment ----------

    @staticmethod
    def process_mock_payment(card_token: str, amount: Decimal) -> PaymentResult:
        """Case 12.1 — 4242 başarılı, 4000 başarısız, diğerleri hata."""
        now = datetime.now(timezone.utc)

        if card_token == MOCK_PAYMENT_SUCCESS_CARD:
            return PaymentResult(
                success=True,
                transaction_id=f"txn_mock_{uuid.uuid4().hex[:12]}",
                amount=amount,
                timestamp=now,
            )
        elif card_token == MOCK_PAYMENT_FAILURE_CARD:
            return PaymentResult(
                success=False,
                transaction_id=None,
                amount=amount,
                timestamp=now,
            )
        else:
            raise SubscriptionError(
                f"Unknown card token. Use {MOCK_PAYMENT_SUCCESS_CARD} (success) "
                f"or {MOCK_PAYMENT_FAILURE_CARD} (failure)"
            )

    # ---------- Business logic ----------

    async def start_subscription(
        self,
        user_id: UUID,
        plan_type: PlanType,
        card_token: str,
    ) -> tuple[Subscription, PaymentResult]:
        """Yeni abonelik başlat. Önce aktif abonelik yoksa, sonra ödeme, sonra kayıt."""

        # Zaten aktif aboneliği var mı?
        existing = await self.subs.get_active_by_user(user_id)
        if existing is not None:
            raise SubscriptionError(
                "You already have an active subscription. Cancel it first or use PATCH to upgrade."
            )

        # Plan geçerli mi (enum zaten doğruladı)
        details = PLAN_DETAILS[plan_type]

        # Ödeme
        payment = self.process_mock_payment(card_token, details["monthly_price"])
        if not payment.success:
            raise PaymentFailedError("Payment failed. Please check your card.")

        # Abonelik oluştur (30 gün)
        now = datetime.now(timezone.utc)
        subscription = Subscription(
            user_id=user_id,
            plan_type=plan_type,
            remaining_credits=details["credits"],
            status=SubscriptionStatus.ACTIVE,
            started_at=now,
            expires_at=now + timedelta(days=30),
        )
        self.subs.add(subscription)
        await self.session.commit()
        await self.session.refresh(subscription)

        return subscription, payment

    async def get_my_active(self, user_id: UUID) -> Subscription:
        """Aktif aboneliğimi al. Yoksa 404."""
        sub = await self.subs.get_active_by_user(user_id)
        if sub is None:
            raise SubscriptionError("No active subscription")
        return sub

    async def change_plan(
        self,
        user_id: UUID,
        new_plan_type: PlanType,
    ) -> Subscription:
        """Mevcut aboneliği yükselt/düşür. Prorate YOK — basit tutuyoruz."""
        sub = await self.subs.get_active_by_user(user_id)
        if sub is None:
            raise SubscriptionError("No active subscription to change")

        if sub.plan_type == new_plan_type:
            raise SubscriptionError(f"You're already on {new_plan_type.value}")

        new_details = PLAN_DETAILS[new_plan_type]
        sub.plan_type = new_plan_type
        sub.remaining_credits = new_details["credits"]
        await self.session.commit()
        await self.session.refresh(sub)
        return sub

    async def cancel(self, user_id: UUID) -> Subscription:
        """Aboneliği iptal et."""
        sub = await self.subs.get_active_by_user(user_id)
        if sub is None:
            raise SubscriptionError("No active subscription to cancel")

        sub.status = SubscriptionStatus.CANCELLED
        await self.session.commit()
        await self.session.refresh(sub)
        return sub