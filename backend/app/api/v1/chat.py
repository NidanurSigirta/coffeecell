"""Chatbot endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.chat import ChatMessageRequest, ChatMessageResponse
from app.services.chat_service import ChatService

router = APIRouter(prefix="/chat", tags=["AI Barista"])


@router.post(
    "/message",
    response_model=ChatMessageResponse,
    summary="Barista Bot'a mesaj gönder (tool use + history)",
)
async def send_message(
    payload: ChatMessageRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ChatService(db, current_user)
    try:
        reply = await service.send_message(payload.message)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI service error: {e}",
        )
    return ChatMessageResponse(reply=reply, model=settings.ai_model)


@router.delete(
    "/history",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Sohbet geçmişimi sıfırla",
)
async def reset_history(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = ChatService(db, current_user)
    service.reset_history()