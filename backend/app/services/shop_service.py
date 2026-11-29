"""Shop service — business logic for shop search and details."""
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import Product
from app.models.shop import Shop
from app.repositories.shop_repository import ShopRepository


class ShopNotFoundError(Exception):
    """Dükkân bulunamadı."""


class ShopService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.shops = ShopRepository(session)

    async def find_nearby(
        self,
        latitude: float,
        longitude: float,
        radius_meters: int,
        limit: int,
    ) -> list[tuple[Shop, int]]:
        """Yakın dükkânları mesafeleriyle döndür (metre yuvarlanmış)."""
        results = await self.shops.find_nearby(latitude, longitude, radius_meters, limit)
        return [(shop, round(dist)) for shop, dist in results]

    async def get_detail(self, shop_id: UUID) -> Shop:
        shop = await self.shops.get_by_id(shop_id)
        if shop is None:
            raise ShopNotFoundError(f"Shop {shop_id} not found")
        return shop

    async def get_menu(self, shop_id: UUID) -> list[Product]:
        # Önce dükkân var mı kontrol
        await self.get_detail(shop_id)
        return await self.shops.get_menu(shop_id)