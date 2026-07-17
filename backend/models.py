from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class ToolChatMessage(BaseModel):
    role: str
    content: str

class ToolChatRequest(BaseModel):
    history: List[ToolChatMessage]
    user_query: str
    conversation_id: Optional[str] = None
    use_search: Optional[bool] = False
    thinking: Optional[str] = "low"
    provider: str
    model: str
    api_key: str
    base_url: Optional[str] = None

class AiTestSettingsRequest(BaseModel):
    provider: str
    model: Optional[str] = None
    api_key: str
    base_url: Optional[str] = None

class AiTestSettingsResponse(BaseModel):
    success: bool
    message: str
    error_details: Optional[str] = None

class AiModelsRequest(BaseModel):
    provider: str
    api_key: str
    base_url: Optional[str] = None

class AiModelsResponse(BaseModel):
    models: List[str]
    source: str
    note: Optional[str] = None
    error: Optional[str] = None
