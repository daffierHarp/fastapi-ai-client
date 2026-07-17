# FastAPI application entry point: defines the REST/SSE endpoints, CORS, and per-provider model-listing helpers.
import json
import logging
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from models import (
    ToolChatRequest,
    AiTestSettingsRequest,
    AiTestSettingsResponse,
    AiModelsRequest,
    AiModelsResponse
)
from ai_service import get_ai_response, get_ai_chat_stream, estimate_cost

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="FastAPI AI Client Demo")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SSE_STREAM_HEADERS = {
    "Cache-Control": "no-cache, no-transform",
    "Connection": "keep-alive",
    "X-Accel-Buffering": "no",
}

# --- Model Listing Helpers ---

def _openai_fallback():
    return sorted(["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo", "o1-preview", "o1-mini"]), "fallback", None

def _list_openai_models(api_key: str):
    if not api_key:
        return _openai_fallback()
    url = "https://api.openai.com/v1/models"
    headers = {"Authorization": f"Bearer {api_key}"}
    try:
        resp = httpx.get(url, headers=headers, timeout=8)
        if resp.status_code == 200:
            data = resp.json()
            raw_models = [m.get("id") for m in data.get("data", []) if m.get("id")]
            relevant_prefixes = ("gpt-4o", "gpt-4", "gpt-3.5", "o1", "o3")
            models = [m for m in raw_models if any(m.startswith(p) for p in relevant_prefixes)]
            if models:
                return sorted(models), "rest", None
    except Exception as e:
        logger.warning(f"OpenAI models error: {e}")
    return _openai_fallback()

def _openrouter_fallback():
    models = [
        "openai/gpt-4o",
        "openai/gpt-4o-mini",
        "anthropic/claude-3.5-sonnet",
        "google/gemini-flash-1.5",
        "meta-llama/llama-3.1-405b",
    ]
    return sorted(models), "fallback", None

def _list_openrouter_models(api_key: str):
    url = "https://openrouter.ai/api/v1/models"
    headers = {"HTTP-Referer": "http://localhost:8000", "X-Title": "FastAPI AI Client"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    try:
        resp = httpx.get(url, headers=headers, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            models = []
            for item in data.get("data", []):
                if isinstance(item, dict):
                    name = item.get("id") or item.get("name")
                    if name:
                        models.append(name)
            if models:
                return sorted(models), "rest", None
    except Exception as e:
        logger.warning(f"OpenRouter models error: {e}")
    return _openrouter_fallback()

def _kilo_fallback():
    models = [
        "google/gemini-2.0-flash",
        "google/gemini-1.5-flash",
        "openai/gpt-4o",
        "openai/gpt-4o-mini",
        "anthropic/claude-3.5-sonnet",
        "meta-llama/llama-3.3-70b-instruct",
        "deepseek/deepseek-chat",
    ]
    return sorted(models), "fallback", "Common models via Kilo AI Gateway"

def _list_kilo_models(api_key: str):
    url = "https://api.kilo.ai/api/gateway/models"
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    try:
        resp = httpx.get(url, headers=headers, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            models = [item.get("id") for item in data.get("data", []) if item.get("id")]
            if models:
                return sorted(models), "rest", None
    except Exception as e:
        logger.warning(f"Kilo models error: {e}")
    return _kilo_fallback()

def _gemini_fallback():
    return sorted(["gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.5-pro"]), "fallback", None

def _list_gemini_models(api_key: str):
    if not api_key:
        return _gemini_fallback()
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    try:
        resp = httpx.get(url, timeout=8)
        if resp.status_code == 200:
            j = resp.json()
            models = []
            for m in j.get("models", []):
                name = m.get("name")
                if name:
                    if name.startswith("models/"):
                        name = name[7:]
                    models.append(name)
            if models:
                return sorted(list(set(models))), "rest", None
    except Exception as e:
        logger.warning(f"Gemini models error: {e}")
    return _gemini_fallback()

def _list_lmstudio_models(base_url: Optional[str]):
    models = [
        "llama-3.2-3b-instruct",
        "llama-3.1-8b-instruct",
        "llama-3.1-70b-instruct",
        "qwen2.5-7b-instruct",
        "qwen2.5-14b-instruct",
    ]
    return sorted(models), "local", "LM Studio local suggestions"

def _list_ollama_models(base_url: Optional[str]):
    url = (base_url or "http://localhost:11434").rstrip("/") + "/api/tags"
    try:
        resp = httpx.get(url, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            models = [model.get("name") for model in data.get("models", []) if model.get("name")]
            if models:
                return sorted(models), "local", "Models pulled from Ollama"
    except Exception:
        pass
    models = ["llama3.2:3b", "llama3.1:8b", "mistral:7b", "qwen2.5:7b"]
    return sorted(models), "fallback", "Ollama fallback suggestions"

# --- Endpoints ---

@app.post("/api/ai/test", response_model=AiTestSettingsResponse)
async def test_ai_settings_endpoint(request: AiTestSettingsRequest):
    """
    Verify that the supplied provider credentials work by sending a tiny probe prompt
    ("this is a test, reply OK") through `get_ai_response`. Maps common HTTP error codes
    (401, 429, 503, 404) to friendly messages and returns an AiTestSettingsResponse
    with success status, a human-readable message, and optional error details.
    """
    try:
        result = await get_ai_response(
            provider=request.provider,
            model=request.model or "default",
            api_key=request.api_key,
            prompt="this is a test, reply OK",
            base_url=request.base_url
        )
        content = result.get("content", "").strip()
        return AiTestSettingsResponse(success=True, message=f"Test successful! AI replied: {content}")
    except Exception as e:
        error_msg = str(e)
        detailed_message = "API call failed."
        if "401" in error_msg or "Unauthorized" in error_msg:
            detailed_message = "Unauthorized: Invalid API key or disabled access."
        elif "429" in error_msg or "Quota" in error_msg:
            detailed_message = "Rate limit exceeded or quota exhausted. Please check subscription."
        elif "503" in error_msg or "Overloaded" in error_msg:
            detailed_message = "Service unavailable or overloaded. Try again later."
        elif "404" in error_msg:
            detailed_message = "Model not found. Please check the model name."
        return AiTestSettingsResponse(success=False, message=detailed_message, error_details=error_msg)

@app.post("/api/ai/models", response_model=AiModelsResponse)
async def list_models_endpoint(request: AiModelsRequest):
    """
    Return the list of available models for a provider. Dispatches to the provider-specific
    lister (e.g. _list_openai_models, _list_ollama_models). Each lister returns a tuple of
    (models, source, note) where source is one of "rest" | "fallback" | "local" | "error".
    On failure it returns an empty list with source="error" and the exception message.
    """
    prov_lower = request.provider.lower()
    if prov_lower not in ("openai", "openrouter", "gemini", "lmstudio", "ollama", "kilo"):
        raise HTTPException(status_code=400, detail="Unsupported provider")
    try:
        if prov_lower == "openai":
            models, source, note = _list_openai_models(request.api_key)
        elif prov_lower == "openrouter":
            models, source, note = _list_openrouter_models(request.api_key)
        elif prov_lower == "gemini":
            models, source, note = _list_gemini_models(request.api_key)
        elif prov_lower == "kilo":
            models, source, note = _list_kilo_models(request.api_key)
        elif prov_lower == "lmstudio":
            models, source, note = _list_lmstudio_models(request.base_url)
        elif prov_lower == "ollama":
            models, source, note = _list_ollama_models(request.base_url)
        return AiModelsResponse(models=models, source=source, note=note)
    except Exception as e:
        return AiModelsResponse(models=[], source="error", error=str(e))

@app.post("/api/ai/tool-chat")
async def tool_chat_endpoint(request: ToolChatRequest):
    """
    Streaming tool-calling chat endpoint. Wraps `get_ai_chat_stream` in an SSE generator that
    emits progress/content/artifact/metadata/done frames to the client. Trims history to the
    last 12 messages, supplies a fixed context prompt instructing the model when to use the
    calculator and random_greeting tools, and appends a final cost + conversation_id metadata
    frame. Any exception is emitted as an error frame followed by done.
    """
    async def sse_generator():
        accumulated_response = ""
        try:
            yield f"data: {json.dumps({'type': 'progress', 'message': 'Thinking...'})}\n\n"
            
            history_dicts = [{"role": m.role, "content": m.content} for m in request.history]
            if len(history_dicts) > 12:
                history_dicts = history_dicts[-12:]
                
            async for chunk in get_ai_chat_stream(
                provider=request.provider,
                model=request.model,
                api_key=request.api_key,
                history=history_dicts,
                context_prompt=(
                    "You are a helpful AI assistant. You have access to tools to help answer questions. "
                    "If the user asks to calculate or evaluate a math problem, call the 'calculator' tool. "
                    "If they want a greeting, call the 'random_greeting' tool. "
                    "Be concise, action-oriented, and use tools when appropriate."
                ),
                last_response="",
                user_query=request.user_query,
                use_search=request.use_search or False,
                thinking=request.thinking,
                base_url=request.base_url
            ):
                if chunk:
                    if chunk.startswith("data: "):
                        yield chunk
                    else:
                        accumulated_response += chunk
                        yield f"data: {json.dumps({'type': 'content', 'content': chunk})}\n\n"
                        
            cost = estimate_cost(request.provider, request.model, 200, len(accumulated_response) // 4)
            yield f"data: {json.dumps({'type': 'metadata', 'cost': cost, 'conversation_id': request.conversation_id or 'demo-session'})}\n\n"
            yield f"data: {json.dumps({'type': 'done'})}\n\n"
        except Exception as e:
            logger.error(f"Error in tool_chat_endpoint: {e}")
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
            yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return StreamingResponse(sse_generator(), media_type="text/event-stream", headers=SSE_STREAM_HEADERS)
