# Unit tests for the AI service: cost estimation, retry logic, and the tool-calling stream.
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
import httpx
from ai_service import _post_with_retry, estimate_cost, get_ai_chat_stream, get_ai_response

def test_estimate_cost():
    # local provider cost should be 0
    assert estimate_cost("lmstudio", "llama3", 100, 200) == 0.0
    assert estimate_cost("ollama", "llama3", 100, 200) == 0.0
    
    # cloud provider cost should be calculated
    cost_openai = estimate_cost("openai", "gpt-4o-mini", 100000, 100000)
    assert cost_openai > 0.0

@pytest.mark.asyncio
async def test_post_with_retry_success():
    client_mock = MagicMock(spec=httpx.AsyncClient)
    response_mock = MagicMock(spec=httpx.Response)
    response_mock.status_code = 200
    
    client_mock.post = AsyncMock(return_value=response_mock)
    
    res = await _post_with_retry(client_mock, "http://test", {}, {})
    assert res == response_mock
    assert client_mock.post.call_count == 1

@pytest.mark.asyncio
async def test_post_with_retry_fails_then_succeeds():
    client_mock = MagicMock(spec=httpx.AsyncClient)
    response_fail = MagicMock(spec=httpx.Response)
    response_fail.status_code = 500
    
    response_success = MagicMock(spec=httpx.Response)
    response_success.status_code = 200
    
    client_mock.post = AsyncMock(side_effect=[response_fail, response_success])
    
    with patch("asyncio.sleep", AsyncMock()):
        res = await _post_with_retry(client_mock, "http://test", {}, {}, max_attempts=2)
        assert res == response_success
        assert client_mock.post.call_count == 2

@pytest.mark.asyncio
async def test_get_ai_chat_stream_no_tools():
    response_mock = MagicMock(spec=httpx.Response)
    response_mock.status_code = 200
    response_mock.json = MagicMock(return_value={
        "choices": [{
            "message": {
                "role": "assistant",
                "content": "Hello world!"
            }
        }]
    })
    
    with patch("ai_service._post_with_retry", AsyncMock(return_value=response_mock)) as mock_post:
        chunks = []
        async for chunk in get_ai_chat_stream(
            provider="openai",
            model="gpt-4o-mini",
            api_key="fake-key",
            history=[],
            context_prompt="Test context",
            last_response="",
            user_query="Hi",
            use_search=False
        ):
            chunks.append(chunk)
            
        full_text = "".join(chunks)
        assert "Hello world!" in full_text
        
        # Verify it passed tools to the POST payload
        called_payload = mock_post.call_args[1]["json_payload"]
        assert "tools" in called_payload
        # Should have calculator and random_greeting registered
        assert len(called_payload["tools"]) >= 2
