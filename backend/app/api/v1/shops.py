"""Shop endpoints — public (auth gerekmez)."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from geoalchemy2.shape import to_shape
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.shop import (
    LocationInfo,
    MenuItemResponse,
    ShopResponse,
    ShopWithDistanceResponse,
)
from app.services.shop_service import ShopNotFoundError, ShopService

router = APIRouter(prefix="/shops", tags=["Shops"])


def _shop_to_response(shop) -> dict:
    """Shop ORM'ini LocationInfo + diğer alanlarla response haline çevir."""
    # PostGIS geography → (lng, lat)
    point = to_shape(shop.location)
    return {
        "id": shop.id,
        "name": shop.name,
        "address": shop.address,
        "location": LocationInfo(latitude=point.y, longitude=point.x),
        "opening_time": shop.opening_time,
        "closing_time": shop.closing_time,
        "rating": shop.rating,
        "rating_count": shop.rating_count,
        "is_active": shop.is_active,
    }


@router.get(
    "",
    response_model=list[ShopWithDistanceResponse],
    summary="Yakındaki dükkânları listele (konum tabanlı)",
)
async def nearby_shops(
    lat: float = Query(..., description="Enlem", examples=[41.0370]),
    lng: float = Query(..., description="Boylam", examples=[28.9850]),
    radius_m: int = Query(5000, ge=100, le=50000, description="Metre cinsinden arama yarıçapı"),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """
    Verilen konuma yakın aktif dükkânları mesafe sıralı döner.
    Case 3.3 — "harita üzerinde yakındaki dükkânları gösterme".
    PostGIS ST_DWithin + ST_Distance ile.
    """
    results = await ShopService(db).find_nearby(lat, lng, radius_m, limit)
    return [
        ShopWithDistanceResponse(**_shop_to_response(shop), distance_meters=dist)
        for shop, dist in results
    ]


@router.get("/{shop_id}", response_model=ShopResponse, summary="Dükkân detayı")
async def shop_detail(shop_id: UUID, db: AsyncSession = Depends(get_db)):
    try:
        shop = await ShopService(db).get_detail(shop_id)
    except ShopNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return ShopResponse(**_shop_to_response(shop))


@router.get(
    "/{shop_id}/menu",
    response_model=list[MenuItemResponse],
    summary="Dükkânın menüsü",
)
async def shop_menu(shop_id: UUID, db: AsyncSession = Depends(get_db)):
    try:
        products = await ShopService(db).get_menu(shop_id)
    except ShopNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return products