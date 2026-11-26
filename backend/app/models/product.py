"""Product model — dükkân menü öğeleri (kahve, çay, yiyecek).

Case referansı: 3.4 Sipariş Yönetimi — menü ve özelleştirme seçenekleri.
"""
from decimal import Decimal
from enum import Enum
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import Boolean, Enum as SQLEnum, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin

if TYPE_CHECKING:
    from app.models.shop import Shop


class ProductCategory(str, Enum):
    """Menü kategorileri."""
    HOT_COFFEE = "HOT_COFFEE"
    COLD_COFFEE = "COLD_COFFEE"
    TEA = "TEA"
    PASTRY = "PASTRY"
    OTHER = "OTHER"


class Product(Base, TimestampMixin):
    """Dükkân menü öğesi — kahve, çay veya yiyecek."""

    __tablename__ = "products"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
    )
    shop_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("shops.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    category: Mapped[ProductCategory] = mapped_column(
        SQLEnum(ProductCategory, name="product_category_enum"),
        nullable=False,
        index=True,
    )

    # Decimal (Numeric) — currency için Float kullanma, yuvarlama hatası olur!
    base_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        comment="Taban fiyat (TL). Seçeneklere göre artabilir.",
    )

    image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    is_available: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )

    # Özelleştirme seçenekleri — esnek yapı için JSONB
    # Örnek: {"sizes": [{"name":"S","price_delta":0},...], "milk_types":[...], "extras":[...]}
    customization_options: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True,
        comment="Boyut, süt, ek shot vb. seçenekler. Esnek yapı için JSONB.",
    )

    # ---------- İlişkiler ----------
    shop: Mapped["Shop"] = relationship(back_populates="products")

    def __repr__(self) -> str:
        return f"<Product id={self.id} name='{self.name}' price={self.base_price}>"