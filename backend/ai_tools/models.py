# Pydantic models describing tool manifests, chat messages, and result artifacts for the tool registry.
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

# Allowed roles for a chat message within the tool-calling conversation.
class ToolChatRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"

# A stored chat message with an id and creation timestamp.
class ToolChatMessage(BaseModel):
    id: str
    role: ToolChatRole
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

# Declarative description of a tool exposed to the AI model (name, schema, capabilities).
class ToolManifestEntry(BaseModel):
    name: str
    description: str
    read_only: bool = True
    requires_confirmation: bool = False
    supports_streaming: bool = False
    input_schema: Dict[str, Any]
    output_schema: Optional[Dict[str, Any]] = None

# A rendered result produced by a tool, surfaced to the frontend as an artifact.
class ResultArtifact(BaseModel):
    id: str
    artifact_type: str
    title: str
    payload: Dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.utcnow)
