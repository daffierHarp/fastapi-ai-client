# AI Communication Guide

This document explains **how** `fastapi-ai-client` talks to AI providers, which libraries it uses, and the message/streaming contracts involved.

## Libraries Used

### Backend
- **FastAPI** — web framework that exposes the REST + SSE endpoints.
- **Uvicorn** — ASGI server running the FastAPI app.
- **HTTPX** (`httpx.AsyncClient`) — async HTTP client that performs the actual calls to each provider's API. Used with `_post_with_retry` for automatic retry on `429` / `5xx`.
- **Pydantic** — request/response validation and tool manifest modeling.
- **python-multipart** — form-data support (if needed by clients).

### Frontend
- **React 19** + **react-router-dom** — UI and routing.
- **Vite** — dev server and bundler (proxies `/api` → backend).
- **TypeScript** — typed request/response/SSE contracts.
- **react-markdown** + **remark-gfm** — renders assistant markdown.
- **Bootstrap 5** / **react-bootstrap** — styling.
- **Vitest** — unit testing.

> The key design choice: **every provider is normalized to the OpenAI Chat Completions schema** (`{"model", "messages", "tools"}`). Gemini is reached through its OpenAI-compatible endpoint, and OpenRouter/Kilo are gateways that already speak that schema. Only Ollama uses its native `/api/chat` shape and is mapped back to the same flow.

## Supported Providers

| Provider | Type | Endpoint | Auth |
|----------|------|----------|------|
| OpenAI | cloud | `https://api.openai.com/v1/chat/completions` | `Bearer` API key |
| OpenRouter | gateway | `https://openrouter.ai/api/v1/chat/completions` | `Bearer` API key |
| Kilo AI | gateway | `https://api.kilo.ai/api/gateway/chat/completions` | `Bearer` API key |
| Gemini | cloud | `https://generativelanguage.googleapis.com/v1beta/openai/chat/completions` | `Bearer` API key |
| LM Studio | local | `http://localhost:1234/v1/chat/completions` | optional |
| Ollama | local | `http://localhost:11434/api/chat` | none |

Each provider is selected via an `elif provider.lower() == "..."` branch in both `get_ai_response` and `get_ai_chat_stream` (`backend/ai_service.py`).

## Two Communication Paths

### 1. Single (non-streaming) response — `get_ai_response`
Used by the **Test Connection** endpoint (`POST /api/ai/test`).
- Builds a message list (optional history + thinking instruction + user prompt).
- POSTs to the provider endpoint with `stream: False`.
- Parses `choices[0].message.content` (or Ollama's `message.content`).
- Estimates token cost via `estimate_cost`.

### 2. Agentic streaming — `get_ai_chat_stream`
Used by the **Tool Chat** endpoint (`POST /api/ai/tool-chat`), returned as Server-Sent Events.

Flow (loops up to `MAX_TOOL_LOOPS = 5`):
1. Build system messages: thinking instruction + context prompt + history + user query.
2. Attach the tool manifests from `registry.get_manifests()` as OpenAI `tools`.
3. POST to the provider with `tools` and `stream: False` (the backend itself streams the *result* to the client via SSE).
4. If the model returns `tool_calls`:
   - Emit a `progress` frame (`"⚙️ Executing <tool>..."`).
   - Execute the tool via `registry.execute_tool(name, args, user_context)`.
   - If the result has an `artifact_type` (`calculator_result` / `greeting_result`), emit an `artifact` frame.
   - Append the tool result as a `role: "tool"` message and loop again.
5. If no tool calls, stream the final answer back to the client in ~30-char chunks.

## Thinking Levels
`_build_thinking_instruction` injects a system instruction based on `thinking` ∈ `disabled | low | mid | high`, controlling how much reasoning the model is asked to show.

## SSE Frame Contract (Backend → Frontend)
The backend streams `text/event-stream` frames. Each line is `data: <json>`. The frontend `streamChat` reader splits on `\n\n` and parses each `data:` line into an `SseFrame`:

```ts
type SseFrame =
  | { type: 'progress'; message: string }       // status updates
  | { type: 'content'; content: string }        // streamed answer chunks
  | { type: 'artifact'; tool: string; data: any } // tool result to render
  | { type: 'error'; message: string }          // error during generation
  | { type: 'metadata'; cost: number; conversation_id: string } // cost tracking
  | { type: 'done' };                            // stream finished
```

## Cost Estimation
`estimate_cost(provider, model, prompt_tokens, completion_tokens)` uses a hard-coded price table (per 1M tokens) per provider/model, defaulting gracefully when a model isn't listed. Token counts fall back to `len(text) // 4` when the provider doesn't return usage.

## Model Listing
`POST /api/ai/models` calls provider-specific listers (`_list_openai_models`, `_list_gemini_models`, etc.). Each returns `(models, source, note)` where `source` is `rest | fallback | local | error`. If the live API fails (or no key), a curated fallback list is returned so the UI still works.
