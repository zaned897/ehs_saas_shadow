from typing import Optional

from fastapi import APIRouter, Request, Header, HTTPException

from src.api.chat_service import run_chat
from src.api.models import ChatRequest, ChatResponse

router = APIRouter(tags=["Chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    http_request: Request,
    authorization: Optional[str] = Header(default=None),
):
    auth = authorization or http_request.headers.get("authorization") or http_request.headers.get("Authorization")
    try:
        result = run_chat(
            message=request.message,
            session_id=request.session_id,
            authorization=auth,
            model_name=request.model_name,
            temperature=request.temperature,
            override_instructions=request.override_instructions,
        )
        return ChatResponse(output=result.get("output", "No response generated."))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
