from pydantic import BaseModel
from typing import Any, Dict

class ChatRequest(BaseModel):
    message: str

class LeadResult(BaseModel):
    captured: bool = False
    data: Dict[str, Any] = {}

class ChatResponse(BaseModel):
    reply: str
    lead: LeadResult