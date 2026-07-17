from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

class ToolChatRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"

class ToolChatMessage(BaseModel):
    id: str
    role: ToolChatRole
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ToolManifestEntry(BaseModel):
    name: str
    description: str
    read_only: bool = True
    requires_confirmation: bool = False
    supports_streaming: bool = False
    input_schema: Dict[str, Any]
    output_schema: Optional[Dict[str, Any]] = None

class ResultArtifact(BaseModel):
    id: str
    artifact_type: str
    title: str
    payload: Dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.utcnow)
