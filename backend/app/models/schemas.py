from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class ChatRequest(BaseModel):
    message: str
    thread_id: Optional[str] = "default"


class ChatResponse(BaseModel):
    reply: str
    tools_used: Optional[list] = []


class InteractionFormCreate(BaseModel):
    hcp_name: str
    rep_name: str
    interaction_type: str  # visit / call / email / virtual
    notes: str
    products_discussed: Optional[list] = []
    samples_distributed: Optional[list] = []
    sentiment: Optional[str] = "neutral"


class InteractionOut(BaseModel):
    id: int
    hcp_id: int
    rep_name: Optional[str]
    interaction_type: Optional[str]
    channel: Optional[str]
    summary: Optional[str]
    sentiment: Optional[str]
    products_discussed: Optional[Any]
    samples_distributed: Optional[Any]
    follow_up_date: Optional[datetime]
    status: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class InteractionEdit(BaseModel):
    updated_notes: Optional[str] = ""
    field_updates: Optional[dict] = {}
