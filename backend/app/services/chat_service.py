"""Chat service — Barista Bot with tool use + conversation history."""
import json

from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.client import openai_client
from app.ai.prompts import BARISTA_SYSTEM_PROMPT
from app.ai.tool_executor import ToolExecutor
from app.ai.tools import TOOLS
from app.core.config import settings
from app.models.user import User


# ---------- In-memory conversation store ----------
# {user_id_str: [message, message, ...]}
# Dev için yeterli. Production'da Redis veya DB kullanılır.
# NOT: Container restart edilirse history sıfırlanır.
_CONVERSATIONS: dict[str, list[dict]] = {}

MAX_HISTORY = 20  # Son N mesaj (token tasarrufu)
MAX_TOOL_ITERATIONS = 5  # Tool loop'un max dönüş sayısı


class ChatService:
    def __init__(self, session: AsyncSession, current_user: User):
        self.session = session
        self.user = current_user
        self.executor = ToolExecutor(session, current_user)

    def _get_history(self) -> list[dict]:
        return _CONVERSATIONS.setdefault(str(self.user.id), [])

    def _trim_history(self, messages: list[dict]) -> list[dict]:
        """Çok uzun olmasın — son N mesaj."""
        if len(messages) <= MAX_HISTORY:
            return messages
        return messages[-MAX_HISTORY:]

    def reset_history(self) -> None:
        _CONVERSATIONS[str(self.user.id)] = []

    async def send_message(self, user_message: str) -> str:
        """
        Kullanıcı mesajını gönder.
        - System prompt + history + yeni mesaj ile LLM çağrılır
        - LLM tool call isterse, tool çalıştırılır, sonuç history'ye eklenir, LLM tekrar çağrılır
        - Loop en fazla MAX_TOOL_ITERATIONS kez
        """
        history = self._get_history()

        # İlk mesajsa system prompt ekle
        if not history:
            history.append({"role": "system", "content": BARISTA_SYSTEM_PROMPT})
            history.append(
                {
                    "role": "system",
                    "content": f"Konuştuğun kullanıcı: {self.user.full_name}",
                }
            )

        history.append({"role": "user", "content": user_message})

        for _ in range(MAX_TOOL_ITERATIONS):
            response = await openai_client.chat.completions.create(
                model=settings.ai_model,
                messages=self._trim_history(history),
                tools=TOOLS,
                tool_choice="auto",
                temperature=0.7,
            )
            msg = response.choices[0].message

            # LLM tool call istiyorsa çalıştır
            if msg.tool_calls:
                # Assistant mesajını history'ye ekle (tool_calls ile)
                history.append(
                    {
                        "role": "assistant",
                        "content": msg.content or "",
                        "tool_calls": [
                            {
                                "id": tc.id,
                                "type": "function",
                                "function": {
                                    "name": tc.function.name,
                                    "arguments": tc.function.arguments,
                                },
                            }
                            for tc in msg.tool_calls
                        ],
                    }
                )

                # Her tool'u çalıştır
                for tc in msg.tool_calls:
                    try:
                        arguments = json.loads(tc.function.arguments)
                    except json.JSONDecodeError:
                        arguments = {}
                    result = await self.executor.execute(tc.function.name, arguments)
                    history.append(
                        {
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "content": result,
                        }
                    )
                # Döngüye devam — LLM bu sonuçları işlesin
                continue

            # Tool call yok, final cevap
            final_reply = msg.content or ""
            history.append({"role": "assistant", "content": final_reply})
            return final_reply

        # Max iteration'ı aştık
        return "Üzgünüm, isteğiniz çok karmaşık. Daha basit bir şekilde sorabilir misiniz?"