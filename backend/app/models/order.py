"""Order and OrderItem models — sipariş sistemi.

Case referansı:
- 3.4 Sipariş Yönetimi (durum akışı: PENDING → ACCEPTED → PREPARING → READY → COMPLETED)
- 7.2 Sipariş Akışı
- 13.2 QR kod yapısı (signature backend'te HMAC-SHA256 ile üretilir, DB'de saklanmaz)
"""
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Enum as SQLEnum, ForeignKey, Integer, Numeric, String
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin

if TYPE_CHECKING:
    from app.models.product import Product
    from app.models.shop import Shop
    from app.models.subscription import Subscription
    from app.models.user import User


class OrderStatus(str, Enum):
    """Sipariş durumları — state machine akışı."""
    PENDING = "PENDING"          # Müşteri oluşturdu, dükkân henüz görmedi
    ACCEPTED = "ACCEPTED"        # Dükkân kabul etti
    PREPARING = "PREPARING"      # Hazırlanıyor
    READY = "READY"              # Hazır, teslim bekliyor
    COMPLETED = "COMPLETED"      # Teslim edildi (QR okutuldu)
    CANCELLED = "CANCELLED"      # İptal edildi


class PaymentMethod(str, Enum):
    """Sipariş hangi hakla yapıldı?"""
    SUBSCRIPTION = "SUBSCRIPTION"  # Abonelik hakkından düştü
    GUEST_PASS = "GUEST_PASS"      # Misafir hakkıyla (Premium 2 / Unlimited 5)


# ============================================================
# Order
# ============================================================

class Order(Base, TimestampMixin):
    """Bir kahve siparişi."""

    __tablename__ = "orders"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    # ---------- İlişkiler (foreign keys) ----------
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    shop_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("shops.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    subscription_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("subscriptions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Hangi abonelikten düştü (nullable — abonelik silinse de sipariş geçmişi kalsın)",
    )

    # ---------- Durum ----------
    status: Mapped[OrderStatus] = mapped_column(
        SQLEnum(OrderStatus, name="order_status_enum"),
        nullable=False,
        default=OrderStatus.PENDING,
        server_default="PENDING",
        index=True,
    )
    payment_method: Mapped[PaymentMethod] = mapped_column(
        SQLEnum(PaymentMethod, name="payment_method_enum"),
        nullable=False,
        default=PaymentMethod.SUBSCRIPTION,
        server_default="SUBSCRIPTION",
    )

    # ---------- Para ----------
    total_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        comment="Siparişin toplam fiyatı (snapshot). Üst bilgi için.",
    )

    # ---------- Ek bilgiler ----------
    notes: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="Müşteri notu, ör: 'Az şekerli lütfen'",
    )
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="QR okutulduğu an",
    )

    # ---------- İlişkiler (Python tarafı) ----------
    user: Mapped["User"] = relationship(back_populates="orders")
    shop: Mapped["Shop"] = relationship(back_populates="orders")
    subscription: Mapped["Subscription | None"] = relationship(back_populates="orders")
    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return (
            f"<Order id={self.id} user={self.user_id} "
            f"shop={self.shop_id} status={self.status.value}>"
        )


# ============================================================
# OrderItem
# ============================================================

class OrderItem(Base, TimestampMixin):
    """Siparişteki tekil ürün — bir sipariş birden fazla OrderItem içerir."""

    __tablename__ = "order_items"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )

    # ---------- İlişkiler ----------
    order_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    product_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    # ---------- Snapshot alanları ----------
    # Ürün adı ve fiyatı anlık snapshot — ürün sonradan silinse/değişse bile
    # sipariş geçmişinde orijinal bilgiler korunur.
    product_name_snapshot: Mapped[str] = mapped_column(String(100), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        comment="Sipariş anındaki birim fiyat (snapshot)",
    )

    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1,
        server_default="1",
    )

    # Seçilen özelleştirmeler: {"size": "L", "milk_type": "oat", "extras": ["extra_shot"]}
    selected_options: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
    )

    # ---------- İlişkiler (Python) ----------
    order: Mapped["Order"] = relationship(back_populates="items")
    product: Mapped["Product"] = relationship()

    def __repr__(self) -> str:
        return (
            f"<OrderItem id={self.id} product='{self.product_name_snapshot}' "
            f"qty={self.quantity} price={self.unit_price}>"
        )