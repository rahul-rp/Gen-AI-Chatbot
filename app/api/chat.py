from fastapi import APIRouter

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import ChatService

router = APIRouter()

chat_service = ChatService()


@router.post(
    "",
    response_model=ChatResponse,
)
async def chat(request: ChatRequest):

    answer = chat_service.ask(request.question)

    return ChatResponse(
        answer=answer
    )