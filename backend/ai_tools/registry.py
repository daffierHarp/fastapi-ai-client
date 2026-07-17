# In-memory registry that stores tool manifests and their async executors, and runs them on demand.
import json
import uuid
import asyncio
from typing import Dict, Any, Callable
from ai_tools.models import ToolManifestEntry

# Holds registered tools (manifest + executor) and provides lookup and execution.
class ToolRegistry:
    def __init__(self):
        self.tools: Dict[str, ToolManifestEntry] = {}
        self._executors: Dict[str, Callable] = {}

    def register(self, manifest: ToolManifestEntry, executor: Callable):
        self.tools[manifest.name] = manifest
        self._executors[manifest.name] = executor

    def get_manifests(self):
        return [t.model_dump() for t in self.tools.values()]

    async def execute_tool(self, name: str, params: Dict[str, Any], user_context: Any = None):
        if name not in self.tools:
            raise ValueError(f"Tool {name} not found")
        
        executor = self._executors[name]
        return await executor(params, user_context)

# Global registry instance
registry = ToolRegistry()
