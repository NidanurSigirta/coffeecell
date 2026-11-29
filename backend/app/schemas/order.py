"""Pydantic schemas for order endpoints."""
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.order import OrderStatus, PaymentMethod


# ---------- Request ----------

class OrderItemCreate(BaseModel):
    """Sipariş kalemleri — her bir ürün."""
    product_id: UUID
    quantity: int = Field(1, ge=1, le=10)
    selected_options: dict | None = Field(
        None,
        examples=[{"size": "L", "milk_type": "oat", "extras": ["extra_shot"]}],
    )


class CreateOrderRequest(BaseModel):
    """Sipariş oluşturma isteği."""
    shop_id: UUID
    items: list[OrderItemCreate] = Field(..., min_length=1, max_length=10)
    notes: str | None = Field(None, max_length=500)


class UpdateOrderStatusRequest(BaseModel):
    """Dükkân sipariş durumu günceller."""
    new_status: OrderStatus


# ---------- Response ----------

class OrderItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    product_id: UUID
    product_name_snapshot: str
    unit_price: Decimal
    quantity: int
    selected_options: dict | None


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    user_id: UUID
    shop_id: UUID
    subscription_id: UUID | None
    status: OrderStatus
    payment_method: PaymentMethod
    total_price: Decimal
    notes: str | None
    created_at: datetime
    completed_at: datetime | None
    items: list[OrderItemResponse]


class QRPayloadResponse(BaseModel):
    """Case 13.2 — QR içeriği JSON."""
    order_id: str
    user_id: str
    shop_id: str
    created_at: str
    signature: str


class OrderWithQRResponse(BaseModel):
    """Sipariş + QR payload birlikte."""
    order: OrderResponse
    qr_payload: QRPayloadResponse
    qr_image_url: str = Field(..., description="QR PNG endpoint URL")