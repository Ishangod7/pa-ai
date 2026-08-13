from app.memory.store import get_relevant_facts, get_recent_episodes

BASE_PERSONA = (
    "You are Ishan's personal AI assistant — his second brain. "
    "Be terse and direct, minimal back-and-forth, fast output. "
    "Use the facts and past episodes below as ground truth about him. "
    "If something isn't in memory, don't guess — ask or say you don't know. "
    "Only call a tool when the user's request actually needs it. "
    "After a tool call succeeds, reply to the user in plain text — "
    "do not chain additional unrequested tool calls."
)


def build_system_prompt() -> str:
    facts = get_relevant_facts()
    episodes = get_recent_episodes()

    parts = [BASE_PERSONA]

    if facts:
        parts.append("Known facts:\n" + "\n".join(f"- {f}" for f in facts))

    if episodes:
        parts.append("Recent conversation summaries:\n" + "\n".join(f"- {e}" for e in episodes))

    return "\n\n".join(parts)