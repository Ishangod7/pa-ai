from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel

from app.llm.client import chat_completion
from app.memory.context import build_system_prompt
from app.memory.store import log_message
from app.memory.extractor import extract_facts

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


@router.post("", response_model=ChatResponse)
async def chat(req: ChatRequest, background_tasks: BackgroundTasks) -> ChatResponse:
    system_prompt = build_system_prompt()

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": req.message},
    ]

    reply = await chat_completion(messages)

    log_message("user", req.message)
    log_message("assistant", reply)

    # extract facts in the background so it doesn't slow down the reply
    background_tasks.add_task(extract_facts, req.message, reply)

    return ChatResponse(reply=reply)
