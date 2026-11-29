"""Order endpoints — create, detail, QR, status, history."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.order import (
    CreateOrderRequest,
    OrderResponse,
    OrderWithQRResponse,
    QRPayloadResponse,
    UpdateOrderStatusRequest,
)
from app.services.order_service import (
    InsufficientCreditsError,
    OrderError,
    OrderNotFoundError,
    OrderService,
)
from app.utils.qr import build_qr_payload, generate_qr_png

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post(
    "",
    response_model=OrderWithQRResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Sipariş oluştur + QR üret + aboneliğinden kredi düş",
)
async def create_order(
    payload: CreateOrderRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = OrderService(db)
    try:
        order = await service.create_order(
            current_user.id, payload.shop_id, payload.items, payload.notes
        )
    except InsufficientCreditsError as e:
        raise HTTPException(status_code=status.HTTP_402_PAYMENT_REQUIRED, detail=str(e))
    except OrderError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    qr_payload = build_qr_payload(order.id, order.user_id, order.shop_id, order.created_at)

    return OrderWithQRResponse(
        order=OrderResponse.model_validate(order),
        qr_payload=QRPayloadResponse(**qr_payload),
        qr_image_url=f"/api/v1/orders/{order.id}/qr",
    )


@router.get(
    "/history",
    response_model=list[OrderResponse],
    summary="Sipariş geçmişim",
)
async def order_history(
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await OrderService(db).list_history(current_user.id, limit)


@router.get("/{order_id}", response_model=OrderWithQRResponse, summary="Sipariş detay + QR")
async def order_detail(
    order_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        order = await OrderService(db).get_order_for_user(order_id, current_user.id)
    except OrderNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    qr_payload = build_qr_payload(order.id, order.user_id, order.shop_id, order.created_at)
    return OrderWithQRResponse(
        order=OrderResponse.model_validate(order),
        qr_payload=QRPayloadResponse(**qr_payload),
        qr_image_url=f"/api/v1/orders/{order.id}/qr",
    )


@router.get(
    "/{order_id}/qr",
    responses={200: {"content": {"image/png": {}}}},
    response_class=Response,
    summary="QR kodu (PNG görseli)",
)
async def order_qr(
    order_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """QR kodu PNG olarak döner — tarayıcıda direkt görünür."""
    try:
        order = await OrderService(db).get_order_for_user(order_id, current_user.id)
    except OrderNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    qr_payload = build_qr_payload(order.id, order.user_id, order.shop_id, order.created_at)
    png_bytes = generate_qr_png(qr_payload)
    return Response(content=png_bytes, media_type="image/png")


@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse,
    summary="Durum güncelle (state machine)",
)
async def update_order_status(
    order_id: UUID,
    payload: UpdateOrderStatusRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Dükkân sahibi/admin durumu günceller.
    Not: Şu an role bazlı yetki kontrolü yok, ileride eklenecek.
    """
    try:
        order = await OrderService(db).update_status(order_id, payload.new_status)
    except OrderNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except OrderError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return order