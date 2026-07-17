# Unit tests for the demo tools (calculator + random greeting) via the tool registry.
import pytest
from ai_tools.registry import registry
import ai_tools # imports tools and registers them

@pytest.mark.asyncio
async def test_calculator_success():
    result = await registry.execute_tool("calculator", {"expression": "2 + 3 * 4"})
    assert result["success"] is True
    assert result["result"] == 14
    assert result["artifact_type"] == "calculator_result"

@pytest.mark.asyncio
async def test_calculator_invalid_expression():
    result = await registry.execute_tool("calculator", {"expression": "2 + invalid_var"})
    assert result["success"] is False
    assert "error" in result

@pytest.mark.asyncio
async def test_calculator_forbidden_eval():
    result = await registry.execute_tool("calculator", {"expression": "__import__('os').system('echo hack')"})
    assert result["success"] is False
    assert "error" in result

@pytest.mark.asyncio
async def test_random_greeting():
    for style in ["formal", "casual", "pirate"]:
        result = await registry.execute_tool("random_greeting", {"name": "Alice", "style": style})
        assert result["success"] is True
        assert result["artifact_type"] == "greeting_result"
        assert "greeting" in result
        assert "Alice" in result["greeting"]
        assert result["style"] == style
