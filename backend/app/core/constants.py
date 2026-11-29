"""Application-wide constants — statik tablolar, sabitler."""
from decimal import Decimal

from app.models.subscription import PlanType


# Plan detayları — case 3.2'deki tablodan (statik; ileride Plan modeli olabilir).
# credits = -1 → sınırsız (UNLIMITED).
PLAN_DETAILS: dict[PlanType, dict] = {
    PlanType.STARTER: {
        "name": "Starter",
        "monthly_price": Decimal("89.99"),
        "credits": 10,
        "guest_passes": 0,
        "features": ["10 kahve/ay", "Tüm anlaşmalı dükkânlar"],
    },
    PlanType.PREMIUM: {
        "name": "Premium",
        "monthly_price": Decimal("149.99"),
        "credits": 20,
        "guest_passes": 2,
        "features": ["20 kahve/ay", "Tüm dükkânlar", "2 misafir hakkı"],
    },
    PlanType.UNLIMITED: {
        "name": "Unlimited",
        "monthly_price": Decimal("249.99"),
        "credits": -1,
        "guest_passes": 5,
        "features": ["Sınırsız kahve", "Tüm dükkânlar", "5 misafir hakkı", "Öncelikli hazırlık"],
    },
}


# Mock payment — case 12.1'den
MOCK_PAYMENT_SUCCESS_CARD = "4242424242424242"
MOCK_PAYMENT_FAILURE_CARD = "4000000000000002"