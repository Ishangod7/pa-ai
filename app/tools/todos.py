"""
Todo tools — thin wrappers around memory.store so the tool-calling
layer has a uniform async interface, matching web_search.py's shape.
"""
from app.memory.store import add_todo, list_todos, complete_todo


async def todo_add(task: str) -> str:
    add_todo(task)
    return f"Added todo: {task}"


async def todo_list() -> str:
    todos = list_todos()
    if not todos:
        return "No open todos."
    return "\n".join(f"- {t['task']}" for t in todos)


async def todo_complete(task: str) -> str:
    found = complete_todo(task)
    return f"Marked done: {task}" if found else f"Couldn't find an open todo matching: {task}"