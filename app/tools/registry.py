"""
Tool registry — OpenAI-compatible function definitions (Groq/NIM both
use this schema) plus a dispatcher that routes a tool call to the
right Python function.
"""
from app.tools.web_search import web_search
from app.tools.todos import todo_add, todo_list, todo_complete

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": "Search the web for current information not in memory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "todo_add",
            "description": "Add a new task to the user's todo list.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task": {"type": "string", "description": "The task to add"},
                },
                "required": ["task"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "todo_list",
            "description": "List the user's open (not yet completed) todos.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "todo_complete",
            "description": "Mark a todo as done, matched by text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task": {"type": "string", "description": "Text to match against open todos"},
                },
                "required": ["task"],
            },
        },
    },
]

_DISPATCH = {
    "web_search": lambda args: web_search(**args),
    "todo_add": lambda args: todo_add(**args),
    "todo_list": lambda args: todo_list(**args),
    "todo_complete": lambda args: todo_complete(**args),
}


async def call_tool(name: str, arguments: dict) -> str:
    fn = _DISPATCH.get(name)
    if not fn:
        return f"Unknown tool: {name}"
    try:
        return await fn(arguments)
    except Exception as e:  # noqa: BLE001 — surface the error to the LLM instead of crashing
        return f"Tool error: {e}"