"""
Post-conversation fact extraction — Jarvis-style. Call this after a
message exchange to pull out durable facts worth remembering long-term.
Kept as a separate cheap LLM call so it doesn't slow down the main reply.
"""
import json
from app.llm.client import chat_completion
from app.memory.store import add_fact

EXTRACTION_PROMPT = """Extract any durable, worth-remembering facts about the user from this
exchange (preferences, projects, goals, personal details, media being watched, etc).
Ignore small talk. Reply with ONLY a JSON array of objects like:
[{"content": "...", "category": "work|personal|preference|goal|activity"}]
If nothing is worth remembering, reply with []."""


async def extract_facts(user_message: str, assistant_reply: str) -> None:
    messages = [
        {"role": "system", "content": EXTRACTION_PROMPT},
        {"role": "user", "content": f"User: {user_message}\nAssistant: {assistant_reply}"},
    ]
    try:
        message = await chat_completion(messages, temperature=0.0)
        raw = message.get("content") or "[]"
        facts = json.loads(raw)
    except Exception:
        return  # never let extraction failure break the main chat flow

    for fact in facts:
        content = fact.get("content")
        category = fact.get("category")
        if content:
            add_fact(content, category)