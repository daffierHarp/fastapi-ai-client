# Pydantic request/response models that define the API contract for the FastAPI backend.
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

# A single chat message exchanged with the AI provider (role + content).
class ToolChatMessage(BaseModel):
    role: str
    content: str

# Request body for the streaming tool-chat endpoint (POST /api/ai/tool-chat).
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

# Request body for the connection test endpoint (POST /api/ai/test).
class AiTestSettingsRequest(BaseModel):
    provider: str
    model: Optional[str] = None
    api_key: str
    base_url: Optional[str] = None

# Response returned by the connection test endpoint.
class AiTestSettingsResponse(BaseModel):
    success: bool
    message: str
    error_details: Optional[str] = None

# Request body for the model-listing endpoint (POST /api/ai/models).
class AiModelsRequest(BaseModel):
    provider: str
    api_key: str
    base_url: Optional[str] = None

# Response returned by the model-listing endpoint, including the source of the list.
class AiModelsResponse(BaseModel):
    models: List[str]
    source: str
    note: Optional[str] = None
    error: Optional[str] = None
