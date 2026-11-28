"""Pydantic schemas for user-related responses."""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.user import UserRole


class UserResponse(BaseModel):
    """Kullanıcı bilgisi — hassas alanlar hariç."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    phone_number: str
    full_name: str
    email: str | None
    role: UserRole
    is_active: bool
    created_at: datetime