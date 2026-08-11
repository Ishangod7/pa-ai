from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.memory.store import upsert_media, get_media

router = APIRouter(prefix="/media", tags=["media"])


class MediaUpdate(BaseModel):
    title: str
    media_type: str  # anime | show | movie | book | game | other
    last_position: str
    status: str = "watching"


@router.post("")
def update_media(payload: MediaUpdate) -> dict:
    upsert_media(payload.title, payload.media_type, payload.last_position, payload.status)
    return {"ok": True}


@router.get("/{title}")
def lookup_media(title: str) -> dict:
    result = get_media(title)
    if not result:
        raise HTTPException(status_code=404, detail="Not tracked yet")
    return result
