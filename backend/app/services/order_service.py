"""Order service — create, status transitions, with transactional credit deduction."""
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import Order, OrderItem, OrderStatus, PaymentMethod
from app.models.product import Product
from app.models.subscription import Subscription, SubscriptionStatus
from app.repositories.order_repository import OrderRepository
from app.schemas.order import OrderItemCreate


class OrderError(Exception):
    """Business logic errors."""


class InsufficientCreditsError(OrderError):
    pass


class OrderNotFoundError(OrderError):
    pass


# Hangi durumdan hangi duruma geçilebilir (state machine)
VALID_TRANSITIONS: dict[OrderStatus, set[OrderStatus]] = {
    OrderStatus.PENDING: {OrderStatus.ACCEPTED, OrderStatus.CANCELLED},
    OrderStatus.ACCEPTED: {OrderStatus.PREPARING, OrderStatus.CANCELLED},
    OrderStatus.PREPARING: {OrderStatus.READY, OrderStatus.CANCELLED},
    OrderStatus.READY: {OrderStatus.COMPLETED},
    OrderStatus.COMPLETED: set(),  # terminal
    OrderStatus.CANCELLED: set(),  # terminal
}


class OrderService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.orders = OrderRepository(session)

    async def create_order(
        self,
        user_id: UUID,
        shop_id: UUID,
        items_data: list[OrderItemCreate],
        notes: str | None,
    ) -> Order:
        """
        TRANSACTIONAL:
        1. Aktif abonelik var mı?
        2. Her ürünün bu dükkâna ait olduğunu doğrula + fiyat al
        3. Toplam kahve sayısı kredi yetiyor mu?
        4. Order + items oluştur
        5. Abonelikten kredi düş
        6. Tek commit — hata olursa her şey rollback olur
        """
        try:
            # 1. Aktif abonelik
            sub_result = await self.session.execute(
                select(Subscription).where(
                    Subscription.user_id == user_id,
                    Subscription.status == SubscriptionStatus.ACTIVE,
                )
            )
            subscription = sub_result.scalar_one_or_none()
            if subscription is None:
                raise OrderError("No active subscription — please subscribe first")

            # 2. Ürünleri getir ve dükkâna ait mi kontrol
            product_ids = [item.product_id for item in items_data]
            product_result = await self.session.execute(
                select(Product).where(Product.id.in_(product_ids))
            )
            products = {p.id: p for p in product_result.scalars().all()}

            if len(products) != len(set(product_ids)):
                raise OrderError("One or more products not found")

            for item in items_data:
                product = products[item.product_id]
                if product.shop_id != shop_id:
                    raise OrderError(f"Product '{product.name}' does not belong to this shop")
                if not product.is_available:
                    raise OrderError(f"Product '{product.name}' is not available")

            # 3. Kredi kontrol (UNLIMITED = -1 her zaman yeterli)
            total_coffees = sum(item.quantity for item in items_data)
            if subscription.remaining_credits != -1 and subscription.remaining_credits < total_coffees:
                raise InsufficientCreditsError(
                    f"Insufficient credits: {subscription.remaining_credits} available, {total_coffees} needed"
                )

            # 4. Toplam fiyat (snapshot — ürün fiyatı anlık)
            total_price = sum(
                (products[item.product_id].base_price * item.quantity for item in items_data),
                start=Decimal("0"),
            )

            # 5. Order oluştur
            order = Order(
                user_id=user_id,
                shop_id=shop_id,
                subscription_id=subscription.id,
                status=OrderStatus.PENDING,
                payment_method=PaymentMethod.SUBSCRIPTION,
                total_price=total_price,
                notes=notes,
            )
            self.orders.add(order)
            await self.session.flush()  # order.id atansın

            # 6. Order items
            for item in items_data:
                product = products[item.product_id]
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    product_name_snapshot=product.name,
                    unit_price=product.base_price,
                    quantity=item.quantity,
                    selected_options=item.selected_options,
                )
                self.session.add(order_item)

            # 7. Abonelik kredisini düş (UNLIMITED hariç)
            if subscription.remaining_credits != -1:
                subscription.remaining_credits -= total_coffees

            # 8. Tek commit — tüm değişiklikler atomik
            await self.session.commit()

            # Refresh + items yükle
            await self.session.refresh(order, attribute_names=["items"])
            return order

        except Exception:
            await self.session.rollback()
            raise

    async def get_order_for_user(self, order_id: UUID, user_id: UUID) -> Order:
        order = await self.orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        if order.user_id != user_id:
            raise OrderNotFoundError(f"Order {order_id} not found")  # güvenlik: info sızdırma
        return order

    async def update_status(self, order_id: UUID, new_status: OrderStatus) -> Order:
        """State machine ile durum güncelle."""
        order = await self.orders.get_by_id(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")

        allowed = VALID_TRANSITIONS[order.status]
        if new_status not in allowed:
            raise OrderError(
                f"Invalid transition: {order.status.value} → {new_status.value}. "
                f"Allowed: {', '.join(s.value for s in allowed) or '(terminal state)'}"
            )

        order.status = new_status
        if new_status == OrderStatus.COMPLETED:
            order.completed_at = datetime.now(timezone.utc)

        await self.session.commit()
        await self.session.refresh(order, attribute_names=["items"])
        return order

    async def list_history(self, user_id: UUID, limit: int = 20) -> list[Order]:
        return await self.orders.list_by_user(user_id, limit)