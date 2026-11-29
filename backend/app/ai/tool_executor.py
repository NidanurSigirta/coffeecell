"""Tool execution layer — LLM'in çağırdığı tool'ları gerçek service'lere bağlar."""
import json
from decimal import Decimal
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.order import OrderItemCreate
from app.services.order_service import OrderError, OrderService
from app.services.shop_service import ShopService
from app.utils.qr import build_qr_payload


def _decimal_to_str(obj):
    """Decimal, UUID, datetime gibi tipleri JSON'a çevirme helper."""
    if isinstance(obj, Decimal):
        return str(obj)
    if hasattr(obj, "isoformat"):
        return obj.isoformat()
    return str(obj)


class ToolExecutor:
    """LLM'den gelen tool_call'ları backend service'lere yönlendirir."""

    def __init__(self, session: AsyncSession, current_user: User):
        self.session = session
        self.user = current_user
        self.shops = ShopService(session)
        self.orders = OrderService(session)

    async def execute(self, name: str, arguments: dict) -> str:
        """Tool'u çalıştır, sonucu LLM'in anlayacağı JSON string olarak dön."""
        try:
            if name == "find_nearby_shops":
                return await self._find_nearby_shops(**arguments)
            if name == "get_shop_menu":
                return await self._get_shop_menu(**arguments)
            if name == "create_order":
                return await self._create_order(**arguments)
            if name == "get_my_orders":
                return await self._get_my_orders(**arguments)
            return json.dumps({"error": f"Unknown tool: {name}"})
        except Exception as e:
            return json.dumps({"error": str(e)})

    async def _find_nearby_shops(
        self, latitude: float, longitude: float, radius_meters: int = 5000
    ) -> str:
        results = await self.shops.find_nearby(latitude, longitude, radius_meters, limit=10)
        payload = [
            {
                "shop_id": str(shop.id),
                "name": shop.name,
                "address": shop.address,
                "distance_meters": dist,
                "rating": shop.rating,
            }
            for shop, dist in results
        ]
        return json.dumps({"shops": payload}, default=_decimal_to_str)

    async def _get_shop_menu(self, shop_id: str) -> str:
        products = await self.shops.get_menu(UUID(shop_id))
        payload = [
            {
                "product_id": str(p.id),
                "name": p.name,
                "category": p.category.value if hasattr(p.category, "value") else p.category,
                "base_price": str(p.base_price),
                "description": p.description,
                "customization_options": p.customization_options,
            }
            for p in products
        ]
        return json.dumps({"menu": payload}, default=_decimal_to_str)

    async def _create_order(self, shop_id: str, items: list, notes: str | None = None) -> str:
        items_data = [
            OrderItemCreate(
                product_id=UUID(it["product_id"]),
                quantity=it.get("quantity", 1),
                selected_options=it.get("selected_options"),
            )
            for it in items
        ]
        try:
            order = await self.orders.create_order(
                self.user.id, UUID(shop_id), items_data, notes
            )
        except OrderError as e:
            return json.dumps({"error": str(e)})

        qr = build_qr_payload(order.id, order.user_id, order.shop_id, order.created_at)
        return json.dumps(
            {
                "success": True,
                "order_id": str(order.id),
                "status": order.status.value,
                "total_price": str(order.total_price),
                "qr_payload": qr,
                "qr_image_url": f"/api/v1/orders/{order.id}/qr",
            },
            default=_decimal_to_str,
        )

    async def _get_my_orders(self, limit: int = 5) -> str:
        orders = await self.orders.list_history(self.user.id, limit)
        payload = [
            {
                "order_id": str(o.id),
                "status": o.status.value,
                "total_price": str(o.total_price),
                "created_at": o.created_at.isoformat(),
                "items": [
                    {"name": it.product_name_snapshot, "quantity": it.quantity}
                    for it in o.items
                ],
            }
            for o in orders
        ]
        return json.dumps({"orders": payload}, default=_decimal_to_str)