"""
Docstring for src.api.routers.sessions
"""

from typing import Optional
from fastapi import APIRouter, HTTPException, Header
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage, BaseMessage
from src.agent.core import get_db_pool, get_checkpointer
from src.agent.repository import SessionRepository

router = APIRouter(
    prefix="/sessions",
    tags=["Session Management"]
)

@router.get("/")
def list_sessions(limit: int = 20, offset: int = 0):
    pool = get_db_pool()
    repo = SessionRepository(pool)

    try: 
        session_ids = repo.list_thread_ids(limit=limit, offset=offset)
        return {
            "count": len(session_ids),
            "limit": limit,
            "offset": offset,
            "sessions": session_ids
        }
    except Exception as e:
        print(f"Error listing sessions: {e}")
        raise HTTPException(status_code=500, detail="Database access error")

def fetch_session_history(session_id: str):
    checkpointer = get_checkpointer()
    config = {"configurable": {"thread_id": session_id}}
    tuple_result = checkpointer.get_tuple(config)
    if tuple_result is None:
        return None
    checkpoint = tuple_result[1]
    channel_values = checkpoint.get("channel_values") or {}
    messages_list = channel_values.get("messages") or []

    def content_to_str(content) -> str:
        if content is None:
            return ""
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            parts = []
            for block in content:
                if isinstance(block, str):
                    parts.append(block)
                elif isinstance(block, dict) and "text" in block:
                    parts.append(block["text"])
                else:
                    parts.append(str(block))
            return "\n".join(parts)
        return str(content)

    formatted_history = []
    for msg in messages_list:
        role = "unknown"
        metadata = {}
        if not isinstance(msg, BaseMessage):
            continue
        if isinstance(msg, HumanMessage):
            role = "user"
        elif isinstance(msg, AIMessage):
            role = "agent"
            if msg.tool_calls:
                metadata["tool_calls"] = [tc["name"] for tc in msg.tool_calls]
        elif isinstance(msg, SystemMessage):
            role = "system"
        elif isinstance(msg, ToolMessage):
            role = "tool"
            metadata["tool_name"] = msg.name
        formatted_history.append({
            "role": role,
            "content": content_to_str(getattr(msg, "content", None)),
            "metadata": metadata
        })
    return {"session_id": session_id, "messages": formatted_history}


@router.get("/{session_id}/history")
def get_session_history(session_id: str, authorization: Optional[str] = Header(default=None)):
    try:
        result = fetch_session_history(session_id)
        if result is None:
            raise HTTPException(status_code=404, detail="Session not found or empty")
        return result
    except HTTPException as he:
        raise he
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
