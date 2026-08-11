"""
Memory store — the "second brain" data layer.

Phase 1 keeps recall simple (most recent N facts + episodes) instead of
full vector search, so this works before you've wired up an embedding
model. Swap get_relevant_facts() for real vector search later without
touching the rest of the app.
"""
from datetime import datetime, timezone
from app.memory.db import get_db


def log_message(role: str, content: str) -> None:
    get_db().table("messages").insert({"role": role, "content": content}).execute()


def add_fact(content: str, category: str | None = None) -> None:
    get_db().table("facts").insert({"content": content, "category": category}).execute()


def get_relevant_facts(limit: int = 20) -> list[str]:
    res = (
        get_db()
        .table("facts")
        .select("content")
        .order("updated_at", desc=True)
        .limit(limit)
        .execute()
    )
    return [row["content"] for row in res.data]


def get_recent_episodes(limit: int = 5) -> list[str]:
    res = (
        get_db()
        .table("episodes")
        .select("summary")
        .order("ended_at", desc=True)
        .limit(limit)
        .execute()
    )
    return [row["summary"] for row in res.data]


def save_episode(summary: str, started_at: datetime) -> None:
    get_db().table("episodes").insert(
        {
            "summary": summary,
            "started_at": started_at.isoformat(),
            "ended_at": datetime.now(timezone.utc).isoformat(),
        }
    ).execute()


def upsert_activity(title: str, category: str, last_position: str, status: str = "in_progress") -> None:
    db = get_db()
    existing = db.table("activity_tracker").select("id").ilike("title", title).execute()
    payload = {
        "title": title,
        "category": category,
        "last_position": last_position,
        "status": status,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    if existing.data:
        db.table("activity_tracker").update(payload).eq("id", existing.data[0]["id"]).execute()
    else:
        db.table("activity_tracker").insert(payload).execute()


def get_activity(title: str) -> dict | None:
    res = get_db().table("activity_tracker").select("*").ilike("title", f"%{title}%").execute()
    return res.data[0] if res.data else None


def get_open_activities(limit: int = 10) -> list[dict]:
    """All in-progress/paused activities — used for daily briefings later."""
    res = (
        get_db()
        .table("activity_tracker")
        .select("*")
        .in_("status", ["in_progress", "paused"])
        .order("updated_at", desc=True)
        .limit(limit)
        .execute()
    )
    return res.data


# --- Todos ---

def add_todo(task: str) -> dict:
    res = get_db().table("todos").insert({"task": task}).execute()
    return res.data[0]


def list_todos(include_done: bool = False) -> list[dict]:
    q = get_db().table("todos").select("*").order("created_at", desc=True)
    if not include_done:
        q = q.eq("done", False)
    return q.execute().data


def complete_todo(task_match: str) -> bool:
    """Marks the most recent matching open todo as done. Returns True if found."""
    res = (
        get_db()
        .table("todos")
        .select("id")
        .eq("done", False)
        .ilike("task", f"%{task_match}%")
        .order("created_at", desc=True)
        .limit(1)
        .execute()
    )
    if not res.data:
        return False
    get_db().table("todos").update({"done": True}).eq("id", res.data[0]["id"]).execute()
    return True