# Source Files Guide

This document maps every source file in `fastapi-ai-client` to what it does. The project is split into a **backend** (FastAPI + HTTPX) and a **frontend** (React + Vite + TypeScript).

## Backend (`backend/`)

| File | Purpose |
|------|---------|
| `main.py` | FastAPI application entry point. Defines the REST/SSE endpoints, CORS middleware, and the per-provider model-listing helpers. |
| `ai_service.py` | Core AI communication layer. Contains `get_ai_response` (single non-streaming call), `get_ai_chat_stream` (agentic tool-calling SSE generator), `estimate_cost`, and the thinking-level instruction builder. |
| `models.py` | Pydantic request/response models for the API: `ToolChatRequest`, `AiTestSettingsRequest`/`Response`, `AiModelsRequest`/`Response`. |
| `requirements.txt` | Python dependencies: `fastapi`, `uvicorn`, `pydantic`, `httpx`, `python-multipart`, `pytest`, `pytest-asyncio`. |
| `pytest.ini` | Pytest configuration for the backend test suite. |

### `backend/ai_tools/` — Tool Registry & Demo Tools

| File | Purpose |
|------|---------|
| `__init__.py` | Imports the `registry` singleton and triggers `tools` registration on import. |
| `registry.py` | Defines `ToolRegistry` and the global `registry` instance. Handles tool registration (`register`), manifest listing (`get_manifests`), and async execution (`execute_tool`). |
| `models.py` | Pydantic models for tools: `ToolManifestEntry` (name, description, input/output schema), `ToolChatMessage`, `ToolChatRole`, `ResultArtifact`. |
| `tools.py` | Registers the two demo tools — `calculator` (safe AST-based arithmetic) and `random_greeting` (style-based greeting generator) — with their executors and OpenAI-compatible manifests. |

### `backend/tests/`

| File | Purpose |
|------|---------|
| `conftest.py` | Pytest fixtures / shared test setup. |
| `test_ai_service.py` | Unit tests for the AI service functions. |
| `test_tools.py` | Unit tests for the tool registry and demo tools. |

## Frontend (`frontend/`)

| File | Purpose |
|------|---------|
| `index.html` | HTML shell with the `#root` mount point. |
| `package.json` | Node dependencies and scripts (`dev`, `build`, `test`, `preview`, `lint`). |
| `tsconfig.json` | TypeScript compiler configuration. |
| `vite.config.ts` | Vite config. Proxies `/api` → `http://localhost:8000` so the frontend can call the backend without CORS issues in dev. |
| `vitest.config.ts` | Vitest (unit test runner) configuration. |

### `frontend/src/`

| File | Purpose |
|------|---------|
| `main.tsx` | React entry point. Mounts `<App />` and imports Bootstrap CSS. |
| `App.tsx` | Top-level router (HashRouter). Defines the nav bar and routes: `/setup` → `SetupPage`, `/chat` → `ChatPage`. |
| `types.ts` | Shared TypeScript types: request/response contracts, `AiClientConfig`, and the `SseFrame` discriminated union. |

#### `frontend/src/api/`

| File | Purpose |
|------|---------|
| `client.ts` | API client. `testConnection`, `fetchModels`, `streamChat` (SSE reader), and `parseSseLine`. Uses `fetch` + `ReadableStream` reader to parse Server-Sent Events. |

#### `frontend/src/storage/`

| File | Purpose |
|------|---------|
| `config.ts` | `localStorage` helpers (`loadConfig`, `saveConfig`, `clearConfig`) for persisting the `AiClientConfig`. |

#### `frontend/src/pages/`

| File | Purpose |
|------|---------|
| `SetupPage.tsx` | Provider setup UI: pick provider, enter API key / base URL, fetch & filter models, set thinking level, test connection, save config. |
| `ChatPage.tsx` | Chat Workbench: sends messages, consumes the SSE stream, accumulates text/artifacts/cost, and renders the conversation. |

#### `frontend/src/components/`

| File | Purpose |
|------|---------|
| `ChatWindow.tsx` | Renders the message list, streaming text, progress spinner, and tool-call artifacts. Uses `react-markdown` for assistant messages. |
| `ModelPicker.tsx` | Model selection input with a "Fetch List" button and filterable suggestion chips. |
| `ProviderSelect.tsx` | Grid of selectable providers (OpenAI, Gemini, OpenRouter, Kilo, LM Studio, Ollama) with type badges. |
| `ToolCallBadge.tsx` | Visual card for a tool result (calculator / greeting), rendered as a premium artifact. |

#### `frontend/src/__tests__/`

| File | Purpose |
|------|---------|
| `client.test.ts` | Unit tests for the API client / SSE parsing. |
| `storage.test.ts` | Unit tests for the `localStorage` config helpers. |

## Root Scripts

| File | Purpose |
|------|---------|
| `setup_dev_env.ps1` | Windows PowerShell: creates the backend venv, installs Python + Node deps. |
| `run_dev.bat` | Starts backend (uvicorn reload) + frontend (vite dev). |
| `run.bat` | Production-style: builds frontend, serves via vite preview + stable backend. |
| `run_tests.bat` | Runs backend + frontend unit tests. |
| `build_front_end.bat` | Builds/verifies the frontend compiles. |
