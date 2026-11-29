"""Pydantic schemas for shop endpoints."""
from datetime import time
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class LocationInfo(BaseModel):
    """GeoJSON POINT yerine basit lat/lng dict."""
    latitude: float
    longitude: float


class ShopResponse(BaseModel):
    """Dükkân detay bilgisi."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    address: str
    location: LocationInfo
    opening_time: time
    closing_time: time
    rating: float
    rating_count: int
    is_active: bool


class ShopWithDistanceResponse(ShopResponse):
    """ShopResponse + mesafe bilgisi (konum sorguları için)."""
    distance_meters: int


class MenuItemResponse(BaseModel):
    """Menüdeki bir ürün."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    category: str
    base_price: Decimal
    image_url: str | None
    is_available: bool
    customization_options: dict | None