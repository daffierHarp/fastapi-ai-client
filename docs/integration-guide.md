# Integration Guide

This guide shows how to reuse `fastapi-ai-client` pieces in your own projects. The architecture is deliberately decoupled so you can lift individual layers without taking the whole app.

## Option A — Reuse the Backend AI Layer

The backend is provider-neutral and tool-aware. To embed it in your own FastAPI app:

1. **Copy these files into your project:**
   - `backend/ai_service.py`
   - `backend/ai_tools/` (the whole directory: `__init__.py`, `registry.py`, `models.py`, `tools.py`)
   - `backend/models.py` (or just the request models you need)

2. **Install dependencies:**
   ```bash
   pip install fastapi uvicorn httpx pydantic
   ```

3. **Wire up an endpoint** (minimal example):
   ```python
   from fastapi import FastAPI
   from fastapi.responses import StreamingResponse
   from ai_service import get_ai_chat_stream, estimate_cost

   app = FastAPI()

   @app.post("/chat")
   async def chat(req: YourChatRequest):
       async def gen():
           async for chunk in get_ai_chat_stream(
               provider=req.provider,
               model=req.model,
               api_key=req.api_key,
               history=req.history,
               context_prompt="You are a helpful assistant.",
               last_response="",
               user_query=req.user_query,
               thinking=req.thinking,
               base_url=req.base_url,
           ):
               yield chunk
       return StreamingResponse(gen(), media_type="text/event-stream")
   ```
   The agentic tool loop in `get_ai_chat_stream` works with **any OpenAI-compatible provider** — no extra code needed.

## Option B — Reuse the Frontend SSE Client

Port two files into your React/TypeScript project:
- `frontend/src/api/client.ts` — the `streamChat` SSE reader + `parseSseLine`.
- `frontend/src/types.ts` — the `SseFrame` contract and request types.

```ts
import { streamChat } from './api/client';

await streamChat(request, (frame) => {
  if (frame.type === 'content') console.log(frame.content);
  if (frame.type === 'artifact') renderTool(frame.tool, frame.data);
  if (frame.type === 'done') stopSpinner();
});
```

The `SseFrame` contract (`progress | content | artifact | error | metadata | done`) is provider-agnostic, so your UI doesn't care which model is behind it.

## Option C — Add a New Provider

In `backend/ai_service.py`, add a branch in **both** `get_ai_response` and `get_ai_chat_stream`:

```python
elif prov_lower == "my-provider":
    endpoint = "https://api.my-provider.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload_model = model or "default-model"
```

If the provider is OpenAI-compatible, nothing else is required. For a non-OpenAI shape (like Ollama), add a custom request/response mapping block. Also add a lister `_list_my_provider_models` and register it in `main.py`'s `list_models_endpoint`. Finally, add the provider to `PROVIDERS` in `frontend/src/components/ProviderSelect.tsx` and `SUGGESTIONS` in `frontend/src/components/ModelPicker.tsx`.

## Option D — Add a New Tool

1. Open `backend/ai_tools/tools.py`.
2. Write an `async` executor that returns a dict. Include an `artifact_type` key if you want a custom frontend artifact.
3. Register it:
   ```python
   from ai_tools.models import ToolManifestEntry
   from ai_tools.registry import registry

   async def _weather_executor(params, user_context=None):
       return {"success": True, "artifact_type": "weather_result", "city": params["city"], "temp": 21}

   registry.register(
       ToolManifestEntry(
           name="weather",
           description="Get the current weather for a city.",
           input_schema={
               "type": "object",
               "properties": {"city": {"type": "string"}},
               "required": ["city"],
           },
       ),
       executor=_weather_executor,
   )
   ```
4. (Optional) Render it on the frontend by extending `frontend/src/components/ToolCallBadge.tsx` to handle `artifact_type == "weather_result"`.

The tool is automatically advertised to the model via `registry.get_manifests()` and executed inside the agentic loop — no endpoint changes required.

## Configuration & Storage
- Backend stores **nothing** — all config (provider, API key, model, thinking level) lives in the browser via `localStorage` (`frontend/src/storage/config.ts`). There is no database or auth.
- For production, move secrets server-side (e.g., env vars) and drop the `api_key` field from the client request.

## Running the Pieces Independently
- **Backend only:** `cd backend && uvicorn main:app --reload --port 8000`
- **Frontend only:** `cd frontend && npm install && npm run dev` (point `vite.config.ts` proxy at your backend).

## Testing
- Backend: `pytest` (uses `pytest.ini`, `pytest-asyncio`).
- Frontend: `npm test` (Vitest).
