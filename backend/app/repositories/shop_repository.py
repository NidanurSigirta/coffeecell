"""Shop repository — includes PostGIS spatial queries."""
from uuid import UUID

from geoalchemy2.functions import ST_DWithin, ST_Distance, ST_SetSRID, ST_MakePoint
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import Product
from app.models.shop import Shop


class ShopRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, shop_id: UUID) -> Shop | None:
        result = await self.session.execute(select(Shop).where(Shop.id == shop_id))
        return result.scalar_one_or_none()

    async def find_nearby(
        self,
        latitude: float,
        longitude: float,
        radius_meters: int,
        limit: int = 20,
    ) -> list[tuple[Shop, float]]:
        """
        Belirtilen noktanın yakınındaki aktif dükkânları mesafe sıralı döndürür.
        PostGIS ST_DWithin (hızlı spatial filter) + ST_Distance (metre cinsinden mesafe).
        """
        # Verilen (lng, lat) noktasını Geography tipine çevir
        user_point = ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)

        stmt = (
            select(
                Shop,
                ST_Distance(Shop.location, user_point).label("distance"),
            )
            .where(
                Shop.is_active == True,  # noqa: E712
                ST_DWithin(Shop.location, user_point, radius_meters),
            )
            .order_by("distance")
            .limit(limit)
        )

        result = await self.session.execute(stmt)
        return [(shop, float(distance)) for shop, distance in result.all()]

    async def get_menu(self, shop_id: UUID) -> list[Product]:
        result = await self.session.execute(
            select(Product)
            .where(Product.shop_id == shop_id, Product.is_available == True)  # noqa: E712
            .order_by(Product.category, Product.base_price)
        )
        return list(result.scalars().all())