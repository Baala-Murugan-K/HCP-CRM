from fastapi import APIRouter
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

from app.agent.graph import hcp_agent
from app.models.schemas import ChatRequest, ChatResponse

router = APIRouter(prefix="/api/chat", tags=["chat"])

# simple in-memory per-thread history (swap for Redis/DB in production)
_THREADS: dict[str, list] = {}


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest):
    history = _THREADS.get(payload.thread_id, [])
    prev_len = len(history)
    history.append(HumanMessage(content=payload.message))

    result = hcp_agent.invoke({"messages": history})
    messages = result["messages"]
    _THREADS[payload.thread_id] = messages

    # collect which tools fired during this turn (for UI transparency)
    new_messages = messages[prev_len:]
    tools_used = [m.name for m in new_messages if isinstance(m, ToolMessage)]

    last_ai = next((m for m in reversed(messages) if isinstance(m, AIMessage) and m.content), None)
    reply = last_ai.content if last_ai else "Sorry, I couldn't process that."
    return ChatResponse(reply=reply, tools_used=tools_used)


@router.post("/reset")
def reset_chat(thread_id: str = "default"):
    _THREADS.pop(thread_id, None)
    return {"status": "reset"}
