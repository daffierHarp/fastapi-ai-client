# Demo tool implementations (calculator + random greeting) registered into the global tool registry.
import ast
import operator
import random
import logging
from typing import Dict, Any
from .registry import registry
from .models import ToolManifestEntry

logger = logging.getLogger(__name__)

# --- Safe Calculator ast implementation ---

_OP_MAP = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: lambda x: x
}

def _safe_eval(node):
    if isinstance(node, ast.Expression):
        return _safe_eval(node.body)
    elif isinstance(node, ast.Num):  # Python < 3.8
        return node.n
    elif isinstance(node, ast.Constant):  # Python >= 3.8
        if isinstance(node.value, (int, float)):
            return node.value
        raise TypeError("Only numbers are allowed")
    elif isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in _OP_MAP:
            raise TypeError(f"Unsupported operator: {op_type.__name__}")
        left = _safe_eval(node.left)
        right = _safe_eval(node.right)
        return _OP_MAP[op_type](left, right)
    elif isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in _OP_MAP:
            raise TypeError(f"Unsupported unary operator: {op_type.__name__}")
        operand = _safe_eval(node.operand)
        return _OP_MAP[op_type](operand)
    else:
        raise TypeError(f"Unsupported expression node: {type(node).__name__}")

async def _calculator_executor(params: Dict[str, Any], user_context: Any = None) -> Dict[str, Any]:
    """
    Safely evaluate a basic arithmetic expression using Python's `ast` module.

    Only numeric literals and a whitelisted set of binary/unary operators
    (+, -, *, /, **, unary +/-) are permitted, so arbitrary code cannot run.
    Returns a dict with `success`, `artifact_type="calculator_result"`,
    the original `expression`, and the computed `result`.
    """
    expression = params.get("expression")
    if not expression:
        return {"success": False, "error": "No expression provided"}
    try:
        parsed = ast.parse(expression, mode='eval')
        result = _safe_eval(parsed)
        return {
            "success": True,
            "artifact_type": "calculator_result",
            "expression": expression,
            "result": result
        }
    except Exception as e:
        logger.error(f"Calculator failed to evaluate '{expression}': {e}")
        return {"success": False, "error": str(e)}

# --- Random Greeting implementation ---

_GREETINGS = {
    "formal": [
        "Good day, {name}. We trust you are well.",
        "Greetings, {name}. How may we assist you today?",
        "Salutations, {name}. It is a pleasure to make your acquaintance."
    ],
    "casual": [
        "Hey {name}! What's up?",
        "Hi {name}! Hope you're having a good one.",
        "Yo {name}, good to see you!"
    ],
    "pirate": [
        "Ahoy, matey {name}! Welcome aboard!",
        "Shiver me timbers, it's {name}!",
        "Arr! Greetings, Captain {name}!"
    ]
}

async def _random_greeting_executor(params: Dict[str, Any], user_context: Any = None) -> Dict[str, Any]:
    """
    Generate a randomized greeting for a given name in one of three styles
    (formal, casual, pirate). Picks a random template for the chosen style,
    formats it with the name, and returns a dict with `success`,
    `artifact_type="greeting_result"`, the `greeting` text, `style`, and `name`.
    Unknown styles fall back to "casual".
    """
    name = params.get("name", "stranger")
    style = params.get("style", "casual").lower()
    
    if style not in _GREETINGS:
        style = "casual"
        
    templates = _GREETINGS[style]
    greeting = random.choice(templates).format(name=name)
    
    return {
        "success": True,
        "artifact_type": "greeting_result",
        "greeting": greeting,
        "style": style,
        "name": name
    }

# --- Register tools ---

registry.register(
    ToolManifestEntry(
        name="calculator",
        description="Safely evaluate arithmetic expressions. Use this tool whenever you need to compute mathematical formulas, calculate percentages, or perform any basic arithmetic. Input parameter is 'expression' (e.g. '12 * (3 + 4)').",
        input_schema={
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "The math expression to evaluate, e.g. '15 * 240 / 100'"
                }
            },
            "required": ["expression"]
        }
    ),
    executor=_calculator_executor
)

registry.register(
    ToolManifestEntry(
        name="random_greeting",
        description="Generates a customized greeting for a user in a specific style (formal, casual, or pirate). Use this tool whenever the user asks for a greeting or asks you to introduce yourself.",
        input_schema={
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "The name of the user to greet"
                },
                "style": {
                    "type": "string",
                    "enum": ["formal", "casual", "pirate"],
                    "description": "The style of greeting to generate"
                }
            },
            "required": ["name"]
        }
    ),
    executor=_random_greeting_executor
)
