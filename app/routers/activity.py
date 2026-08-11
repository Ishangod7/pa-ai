from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.memory.store import upsert_activity, get_activity, get_open_activities

router = APIRouter(prefix="/activity", tags=["activity"])


class ActivityUpdate(BaseModel):
    title: str
    category: str  # anime | shopping | job_search | course | project | other
    last_position: str
    status: str = "in_progress"


@router.post("")
def update_activity(payload: ActivityUpdate) -> dict:
    upsert_activity(payload.title, payload.category, payload.last_position, payload.status)
    return {"ok": True}


@router.get("/open")
def list_open_activities() -> list[dict]:
    """Everything still in progress or paused — 'what am I in the middle of?'"""
    return get_open_activities()


@router.get("/{title}")
def lookup_activity(title: str) -> dict:
    result = get_activity(title)
    if not result:
        raise HTTPException(status_code=404, detail="Not tracked yet")
    return result
