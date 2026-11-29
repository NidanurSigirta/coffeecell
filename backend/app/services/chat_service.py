"""Chat service — Barista Bot business logic."""
from app.ai.client import openai_client
from app.ai.prompts import BARISTA_SYSTEM_PROMPT
from app.core.config import settings


class ChatService:
    async def send_message(self, user_message: str, user_name: str) -> str:
        """Kullanıcının mesajını Barista Bot'a gönder, cevabı al."""
        response = await openai_client.chat.completions.create(
            model=settings.ai_model,
            messages=[
                {"role": "system", "content": BARISTA_SYSTEM_PROMPT},
                {
                    "role": "system",
                    "content": f"Konuştuğun kullanıcı: {user_name}",
                },
                {"role": "user", "content": user_message},
            ],
            temperature=0.7,
            max_tokens=500,
        )
        return response.choices[0].message.content or ""