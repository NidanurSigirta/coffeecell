"""Pydantic schemas for subscription endpoints."""
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.subscription import PlanType, SubscriptionStatus


# ---------- Plan listesi ----------

class PlanInfo(BaseModel):
    """Statik plan bilgisi — /plans endpoint için."""
    type: PlanType
    name: str
    monthly_price: Decimal
    credits: int = Field(..., description="-1 = sınırsız")
    guest_passes: int
    features: list[str]


# ---------- Mock payment ----------

class StartSubscriptionRequest(BaseModel):
    """Yeni abonelik başlat — mock card token ile ödeme."""
    plan_type: PlanType
    card_token: str = Field(
        ...,
        description="Mock kart numarası. 4242... başarılı, 4000... başarısız",
        examples=["4242424242424242"],
    )


class UpdateSubscriptionRequest(BaseModel):
    """Paket yükseltme / düşürme."""
    new_plan_type: PlanType


class PaymentResult(BaseModel):
    """Simüle edilmiş ödeme sonucu."""
    success: bool
    transaction_id: str | None = None
    amount: Decimal
    timestamp: datetime


# ---------- Response ----------

class SubscriptionResponse(BaseModel):
    """Bir aboneliğin tam bilgisi."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    plan_type: PlanType
    remaining_credits: int
    status: SubscriptionStatus
    started_at: datetime
    expires_at: datetime
    created_at: datetime


class StartSubscriptionResponse(BaseModel):
    """Yeni abonelik + ödeme bilgisi."""
    subscription: SubscriptionResponse
    payment: PaymentResult