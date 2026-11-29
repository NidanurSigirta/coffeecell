"""Subscription endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.subscription import (
    PlanInfo,
    StartSubscriptionRequest,
    StartSubscriptionResponse,
    SubscriptionResponse,
    UpdateSubscriptionRequest,
)
from app.services.subscription_service import (
    PaymentFailedError,
    SubscriptionError,
    SubscriptionService,
)

router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])


@router.get("/plans", response_model=list[PlanInfo], summary="3 paketi listele")
def list_plans():
    """Public endpoint — auth gerekmez."""
    return SubscriptionService.list_plans()


@router.post(
    "",
    response_model=StartSubscriptionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Yeni abonelik başlat (mock payment)",
)
async def start_subscription(
    payload: StartSubscriptionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = SubscriptionService(db)
    try:
        sub, payment = await service.start_subscription(
            current_user.id, payload.plan_type, payload.card_token
        )
    except PaymentFailedError as e:
        raise HTTPException(status_code=status.HTTP_402_PAYMENT_REQUIRED, detail=str(e))
    except SubscriptionError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    return StartSubscriptionResponse(
        subscription=SubscriptionResponse.model_validate(sub),
        payment=payment,
    )


@router.get("/me", response_model=SubscriptionResponse, summary="Aktif aboneliğim")
async def my_subscription(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        sub = await SubscriptionService(db).get_my_active(current_user.id)
    except SubscriptionError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return sub


@router.patch("/me", response_model=SubscriptionResponse, summary="Paket değiştir")
async def update_my_subscription(
    payload: UpdateSubscriptionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        sub = await SubscriptionService(db).change_plan(
            current_user.id, payload.new_plan_type
        )
    except SubscriptionError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return sub


@router.delete("/me", response_model=SubscriptionResponse, summary="Aboneliği iptal et")
async def cancel_my_subscription(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        sub = await SubscriptionService(db).cancel(current_user.id)
    except SubscriptionError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    return sub