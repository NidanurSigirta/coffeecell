"""OpenAI function/tool definitions for Barista Bot."""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "find_nearby_shops",
            "description": (
                "Kullanıcının konumuna yakın aktif CoffeeCell dükkânlarını bulur. "
                "Eğer kullanıcı konumunu söylemediyse önce konumunu sor (ör: 'Hangi semtte?'). "
                "Taksim için lat=41.0370, lng=28.9850 kullan; Kadıköy için 40.9887, 29.0276."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "latitude": {"type": "number", "description": "Enlem (ör: 41.0370 Taksim için)"},
                    "longitude": {"type": "number", "description": "Boylam (ör: 28.9850 Taksim için)"},
                    "radius_meters": {
                        "type": "integer",
                        "description": "Arama yarıçapı metre cinsinden",
                        "default": 5000,
                    },
                },
                "required": ["latitude", "longitude"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_shop_menu",
            "description": "Bir dükkânın menüsünü (kahveler, çaylar, atıştırmalıklar) listeler.",
            "parameters": {
                "type": "object",
                "properties": {
                    "shop_id": {"type": "string", "description": "Dükkânın UUID'si"},
                },
                "required": ["shop_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_order",
            "description": (
                "Kullanıcı için gerçek bir sipariş oluşturur. Abonelikten kredi düşer, QR kod üretilir. "
                "Kullanıcıya önce özet gösterip ONAY almadan BU FONKSIYONU ÇAĞIRMA. "
                "Kullanıcı 'evet, sipariş ver' gibi net onay verdikten sonra çağır."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "shop_id": {"type": "string", "description": "Dükkânın UUID'si"},
                    "items": {
                        "type": "array",
                        "description": "Sipariş kalemleri",
                        "items": {
                            "type": "object",
                            "properties": {
                                "product_id": {"type": "string", "description": "Ürün UUID'si"},
                                "quantity": {"type": "integer", "default": 1},
                                "selected_options": {
                                    "type": "object",
                                    "description": "Seçimler, ör: {'size':'L','milk_type':'oat'}",
                                },
                            },
                            "required": ["product_id"],
                        },
                    },
                    "notes": {"type": "string", "description": "Barista'ya özel not (opsiyonel)"},
                },
                "required": ["shop_id", "items"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_my_orders",
            "description": "Kullanıcının son siparişlerini listeler (geçmiş).",
            "parameters": {
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "default": 5},
                },
            },
        },
    },
]