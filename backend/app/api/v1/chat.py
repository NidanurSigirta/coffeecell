"""Chatbot endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.chat import ChatMessageRequest, ChatMessageResponse
from app.services.chat_service import ChatService

router = APIRouter(prefix="/chat", tags=["AI Barista"])


@router.post(
    "/message",
    response_model=ChatMessageResponse,
    summary="Barista Bot'a mesaj gönder",
)
async def send_message(
    payload: ChatMessageRequest,
    current_user: User = Depends(get_current_user),
):
    service = ChatService()
    try:
        reply = await service.send_message(payload.message, current_user.full_name)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI service error: {e}",
        )
    return ChatMessageResponse(reply=reply, model=settings.ai_model)