"""QR code generation + HMAC-SHA256 signature.

Case 13.2 — QR içeriği JSON formatında, signature HMAC-SHA256 ile.
Dükkân QR'ı taradığında signature'ı doğrular → sahteyi reddeder.
"""
import hashlib
import hmac
import io
import json
from datetime import datetime
from uuid import UUID

import qrcode

from app.core.config import settings


def _canonical_message(order_id: UUID, user_id: UUID, shop_id: UUID, created_at: datetime) -> bytes:
    """İmza için deterministik mesaj — anahtarlar sıralı, aynı veri aynı mesaj."""
    payload = {
        "order_id": str(order_id),
        "user_id": str(user_id),
        "shop_id": str(shop_id),
        "created_at": created_at.isoformat(),
    }
    return json.dumps(payload, sort_keys=True).encode("utf-8")


def sign_order(order_id: UUID, user_id: UUID, shop_id: UUID, created_at: datetime) -> str:
    """HMAC-SHA256 ile sipariş imzala. Hex string döner."""
    message = _canonical_message(order_id, user_id, shop_id, created_at)
    signature = hmac.new(
        settings.qr_hmac_secret.encode("utf-8"),
        message,
        hashlib.sha256,
    ).hexdigest()
    return signature


def verify_signature(
    order_id: UUID,
    user_id: UUID,
    shop_id: UUID,
    created_at: datetime,
    provided_signature: str,
) -> bool:
    """İmzayı doğrula — zaman saldırısına karşı güvenli karşılaştırma."""
    expected = sign_order(order_id, user_id, shop_id, created_at)
    return hmac.compare_digest(expected, provided_signature)


def build_qr_payload(
    order_id: UUID, user_id: UUID, shop_id: UUID, created_at: datetime
) -> dict:
    """Case 13.2 formatında QR içeriği."""
    return {
        "order_id": str(order_id),
        "user_id": str(user_id),
        "shop_id": str(shop_id),
        "created_at": created_at.isoformat(),
        "signature": sign_order(order_id, user_id, shop_id, created_at),
    }


def generate_qr_png(payload: dict) -> bytes:
    """Payload'u QR PNG'e çevir."""
    content = json.dumps(payload, sort_keys=True)
    img = qrcode.make(content)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()