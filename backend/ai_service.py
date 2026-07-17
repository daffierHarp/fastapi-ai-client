# Core AI communication layer: provider-neutral request building, retries, cost estimation, and the agentic tool-calling stream.
import os
import json
import asyncio
import httpx
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

THINKING_LEVELS = {"disabled", "low", "mid", "high"}

def _normalize_thinking_level(thinking: Optional[str], fallback: str = "low") -> str:
    level = str(thinking or fallback).strip().lower()
    if level not in THINKING_LEVELS:
        return fallback
    return level

def _build_thinking_instruction(thinking: Optional[str], context: str = "general") -> str:
    level = _normalize_thinking_level(thinking)
    if level == "disabled":
        instruction = (
            "THINKING MODE: disabled. Answer directly, keep the response concise, "
            "and avoid step-by-step reasoning or internal deliberation."
        )
    elif level == "low":
        instruction = (
            "THINKING MODE: low. Use light reasoning and short explanations. "
            "Prefer crisp, focused answers."
        )
    elif level == "mid":
        instruction = (
            "THINKING MODE: mid. Use balanced reasoning with a moderate amount of explanation."
        )
    else:
        instruction = (
            "THINKING MODE: high. Use thorough reasoning and cover the important tradeoffs "
            "while still keeping the answer readable and not overly verbose."
        )

    if context == "workbench":
        instruction += " In AI Workbench, keep the answer tool-oriented and action-first."

    return instruction

def _prepend_system_message(messages: List[Dict[str, str]], instruction: Optional[str]) -> List[Dict[str, str]]:
    if not instruction:
        return messages
    return [{"role": "system", "content": instruction}] + messages

async def _post_with_retry(
    client: httpx.AsyncClient,
    endpoint: str,
    headers: Dict[str, str],
    json_payload: Dict[str, Any],
    timeout: float = 60.0,
    max_attempts: int = 3
) -> httpx.Response:
    last_exc = None
    for attempt in range(max_attempts):
        try:
            response = await client.post(endpoint, headers=headers, json=json_payload, timeout=timeout)
            if response.status_code == 429 or response.status_code >= 500:
                if attempt < max_attempts - 1:
                    wait_time = (attempt + 1) * 2
                    logger.warning(f"HTTP {response.status_code} from {endpoint} (attempt {attempt+1}/{max_attempts}). Retrying in {wait_time}s...")
                    await asyncio.sleep(wait_time)
                    continue
            response.raise_for_status()
            return response
        except Exception as e:
            last_exc = e
            if attempt < max_attempts - 1:
                wait_time = (attempt + 1) * 2
                logger.warning(f"Request exception {e} for {endpoint} (attempt {attempt+1}/{max_attempts}). Retrying in {wait_time}s...")
                await asyncio.sleep(wait_time)
                continue
            raise
    if last_exc:
        raise last_exc

def estimate_cost(provider: str, model: str, prompt_tokens: int, completion_tokens: int) -> float:
    prices = {
        "openai": {
            "gpt-4o": {"prompt": 5.0, "completion": 15.0},
            "gpt-4o-mini": {"prompt": 0.15, "completion": 0.6},
            "default": {"prompt": 0.5, "completion": 1.5},
        },
        "gemini": {
            "gemini-2.0-flash": {"prompt": 0.075, "completion": 0.3},
            "gemini-1.5-flash": {"prompt": 0.075, "completion": 0.3},
            "default": {"prompt": 0.075, "completion": 0.3},
        },
        "openrouter": {
            "default": {"prompt": 1.0, "completion": 2.0}
        },
        "lmstudio": {
            "default": {"prompt": 0.0, "completion": 0.0}
        },
        "ollama": {
            "default": {"prompt": 0.0, "completion": 0.0}
        },
        "kilo": {
            "default": {"prompt": 0.5, "completion": 1.5}
        }
    }
    p = prices.get(provider.lower(), prices.get("openrouter"))
    m = p.get(model.lower(), p.get("default", {"prompt": 1.0, "completion": 2.0}))
    cost = (prompt_tokens / 1_000_000 * m["prompt"]) + (completion_tokens / 1_000_000 * m["completion"])
    return round(cost, 6)

async def get_ai_response(
    provider: str,
    model: str,
    api_key: str,
    prompt: str,
    history: Optional[List[Dict[str, str]]] = None,
    use_search: bool = False,
    thinking: Optional[str] = None,
    base_url: Optional[str] = None
) -> Dict[str, Any]:
    """
    Perform a single, non-streaming chat completion against the chosen provider.

    Args:
        provider: One of openai | openrouter | kilo | gemini | lmstudio | ollama.
        model: Model id (falls back to a provider default when empty).
        api_key: Provider API key (optional for local providers).
        prompt: The user's prompt text.
        history: Optional prior messages (role/content dicts) for context.
        use_search: Reserved flag for web-search augmentation (passed through).
        thinking: Thinking level (disabled | low | mid | high) injected as a system instruction.
        base_url: Optional override for the provider endpoint (used by local servers).

    Returns:
        A dict with "content" (the assistant text) and "cost" (estimated USD).
    """
    content = ""
    usage = {"prompt_tokens": 0, "completion_tokens": 0}
    thinking_instruction = _build_thinking_instruction(thinking)
    
    messages = []
    if history:
        messages.extend(history)
    messages = _prepend_system_message(messages, thinking_instruction)
    messages.append({"role": "user", "content": prompt})

    prov_lower = provider.lower()
    
    if prov_lower == "openai":
        endpoint = "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        payload_model = model or "gpt-4o-mini"
    elif prov_lower == "openrouter":
        endpoint = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8000",
            "X-Title": "FastAPI AI Client Demo"
        }
        payload_model = model or "google/gemini-2.0-flash-001"
    elif prov_lower == "kilo":
        endpoint = base_url or "https://api.kilo.ai/api/gateway/chat/completions"
        if not endpoint.endswith("/chat/completions"):
            endpoint = endpoint.rstrip("/") + "/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        payload_model = model or "google/gemini-2.0-flash"
    elif prov_lower == "gemini":
        endpoint = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        payload_model = model or "gemini-1.5-flash"
    elif prov_lower == "lmstudio":
        endpoint = base_url or "http://localhost:1234/v1/chat/completions"
        if not endpoint.endswith("/chat/completions"):
            endpoint = endpoint.rstrip("/") + "/chat/completions"
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        payload_model = model or "local-model"
    elif prov_lower == "ollama":
        endpoint = base_url or "http://localhost:11434/api/chat"
        if not endpoint.endswith("/api/chat"):
            endpoint = endpoint.rstrip("/") + "/api/chat"
        headers = {"Content-Type": "application/json"}
        payload_model = model or "llama3.2"
    else:
        raise ValueError(f"Unsupported provider: {provider}")

    if prov_lower == "ollama":
        async with httpx.AsyncClient() as client:
            response = await client.post(
                endpoint,
                headers=headers,
                json={
                    "model": payload_model,
                    "messages": messages,
                    "stream": False
                },
                timeout=60.0
            )
            response.raise_for_status()
            data = response.json()
            content = data["message"]["content"]
            usage["prompt_tokens"] = data.get("prompt_eval_count", len(prompt) // 4)
            usage["completion_tokens"] = data.get("eval_count", len(content) // 4)
    else:
        async with httpx.AsyncClient() as client:
            response = await _post_with_retry(
                client,
                endpoint,
                headers=headers,
                json_payload={
                    "model": payload_model,
                    "messages": messages
                },
                timeout=60.0
            )
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            u = data.get("usage", {})
            usage["prompt_tokens"] = u.get("prompt_tokens", len(prompt) // 4)
            usage["completion_tokens"] = u.get("completion_tokens", len(content) // 4)

    cost = estimate_cost(provider, payload_model, usage["prompt_tokens"], usage["completion_tokens"])
    return {"content": content, "cost": cost}

async def get_ai_chat_stream(
    provider: str,
    model: str,
    api_key: str,
    history: List[Dict[str, str]],
    context_prompt: str,
    last_response: str,
    user_query: str,
    use_search: bool = False,
    thinking: Optional[str] = None,
    context_data: Optional[Dict[str, Any]] = None,
    user_context: Optional[Dict[str, Any]] = None,
    base_url: Optional[str] = None
):
    """
    Agentic, tool-calling chat generator. Yields Server-Sent Event strings to the client.

    Builds the message list (thinking instruction + context prompt + history + user query),
    attaches the registered tool manifests, and loops (up to MAX_TOOL_LOOPS=5):
      - If the model returns tool_calls, executes each via the registry, emits progress and
        artifact frames, appends tool results, and loops again.
      - If no tool calls, streams the final answer in ~30-char chunks and breaks.

    Args:
        provider: Target provider (openai | openrouter | kilo | gemini | lmstudio | ollama).
        model: Model id (provider default when empty).
        api_key: Provider API key (optional for local providers).
        history: Prior conversation messages (role/content dicts).
        context_prompt: System prompt describing the assistant's role and tool usage.
        last_response: Previously accumulated assistant text (kept for compatibility).
        user_query: The current user message.
        use_search: Reserved web-search flag.
        thinking: Thinking level (disabled | low | mid | high).
        context_data: Optional extra structured context for the model.
        user_context: Optional context forwarded to tool executors.
        base_url: Optional endpoint override for local providers.

    Yields:
        SSE-formatted strings: progress frames, raw content chunks, and artifact frames.
    """
    from ai_tools.registry import registry
    
    messages: List[Dict[str, str]] = []
    thinking_instruction = _build_thinking_instruction(thinking, context="workbench")
    
    messages.append({"role": "system", "content": thinking_instruction})
    messages.append({"role": "system", "content": context_prompt})
    messages.extend(history)
    messages.append({"role": "user", "content": user_query})
    
    tools_list = []
    for m in registry.get_manifests():
        tools_list.append({
            "type": "function",
            "function": {
                "name": m["name"],
                "description": m["description"],
                "parameters": m["input_schema"]
            }
        })
        
    prov_lower = provider.lower()
    
    if prov_lower == "openai":
        endpoint = "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        payload_model = model or "gpt-4o-mini"
    elif prov_lower == "openrouter":
        endpoint = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8000",
            "X-Title": "FastAPI AI Client Demo"
        }
        payload_model = model or "google/gemini-2.0-flash-001"
    elif prov_lower == "kilo":
        endpoint = base_url or "https://api.kilo.ai/api/gateway/chat/completions"
        if not endpoint.endswith("/chat/completions"):
            endpoint = endpoint.rstrip("/") + "/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        payload_model = model or "google/gemini-2.0-flash"
    elif prov_lower == "gemini":
        endpoint = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        payload_model = model or "gemini-1.5-flash"
    elif prov_lower == "lmstudio":
        endpoint = base_url or "http://localhost:1234/v1/chat/completions"
        if not endpoint.endswith("/chat/completions"):
            endpoint = endpoint.rstrip("/") + "/chat/completions"
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        payload_model = model or "local-model"
    elif prov_lower == "ollama":
        endpoint = base_url or "http://localhost:11434/api/chat"
        if not endpoint.endswith("/api/chat"):
            endpoint = endpoint.rstrip("/") + "/api/chat"
        headers = {"Content-Type": "application/json"}
        payload_model = model or "llama3.2"
    else:
        raise ValueError(f"Unsupported provider: {provider}")

    MAX_TOOL_LOOPS = 5
    async with httpx.AsyncClient() as client:
        for loop_count in range(MAX_TOOL_LOOPS):
            if prov_lower == "ollama":
                yield f"data: {json.dumps({'type': 'progress', 'message': 'Generating response...'})}\n\n"
                response = await client.post(
                    endpoint,
                    headers=headers,
                    json={
                        "model": payload_model,
                        "messages": messages,
                        "stream": True
                    },
                    timeout=60.0
                )
                response.raise_for_status()
                async for line in response.iter_lines():
                    if line:
                        j = json.loads(line.decode('utf-8'))
                        chunk_content = j.get("message", {}).get("content", "")
                        if chunk_content:
                            yield chunk_content
                break

            payload = {
                "model": payload_model,
                "messages": messages,
                "tools": tools_list if tools_list else None,
                "stream": False
            }
            if not tools_list:
                payload.pop("tools")

            response = await _post_with_retry(
                client,
                endpoint,
                headers=headers,
                json_payload=payload,
                timeout=120.0
            )
            data = response.json()
            response_msg = data["choices"][0]["message"]
            tool_calls = response_msg.get("tool_calls")
            
            if not tool_calls:
                full_content = response_msg.get("content") or ""
                chunk_size = 30
                for i in range(0, len(full_content), chunk_size):
                    yield full_content[i:i + chunk_size]
                    await asyncio.sleep(0.005)
                break
                
            messages.append(response_msg)
            
            for tc in tool_calls:
                func_name = tc.get("function", {}).get("name")
                args_str = tc.get("function", {}).get("arguments", "{}")
                yield f"data: {json.dumps({'type': 'progress', 'message': f'⚙️ Executing {func_name}...'})}\n\n"
                await asyncio.sleep(0.01)
                
                try:
                    args = json.loads(args_str)
                    result = await registry.execute_tool(func_name, args, user_context=user_context)
                    
                    artifact_type = result.get('artifact_type') if isinstance(result, dict) else None
                    if artifact_type in {"calculator_result", "greeting_result"}:
                        yield f"data: {json.dumps({'type': 'artifact', 'tool': func_name, 'data': result})}\n\n"
                    
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "name": func_name,
                        "content": json.dumps(result, default=str)
                    })
                except Exception as e:
                    logger.error(f"Tool execution failed for {func_name}: {e}")
                    yield f"data: {json.dumps({'type': 'error', 'message': f'Tool {func_name} execution error: {str(e)}'})}\n\n"
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "name": func_name,
                        "content": f"Error executing tool: {str(e)}"
                    })
