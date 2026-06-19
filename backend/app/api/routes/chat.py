from typing import List, Dict, Any
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.services.chat_service import chat_service
from app.core.security import get_current_user

router = APIRouter(prefix="/chat", tags=["Chat Intelligence"])

class ChatMessage(BaseModel):
    message: str
    history: List[Dict[str, str]] = []

@router.post("")
async def send_chat(
    req: ChatMessage,
    current_user: dict = Depends(get_current_user),
):
    """Chat with the Intelligence Agent."""
    result = await chat_service.process_chat(req.message, req.history)
    return result
