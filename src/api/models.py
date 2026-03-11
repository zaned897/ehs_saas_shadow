"""
Docstring for src.api.models
"""

from pydantic import BaseModel
from typing import Optional

class ChatRequest(BaseModel):
    message: str
    session_id: str
    authorization: Optional[str] = None
    model_name: Optional[str] = None
    temperature: Optional[float] = 0.7
    override_instructions: Optional[str] = None

class ChatResponse(BaseModel):
    output: str


class ConfigUpdate(BaseModel):
    model_name: Optional[str] = None
    temperature: Optional[float] = None
    system_prompt_dynamic: Optional[str] = None
    base_url: Optional[str] = None

class LoginRequest(BaseModel):
    email: str
    password: str

class LoginResponse(BaseModel):
    access: str
