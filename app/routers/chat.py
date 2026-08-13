import json
from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel

from app.llm.client import chat_completion
from app.memory.context import build_system_prompt
from app.memory.store import log_message
from app.memory.extractor import extract_facts
from app.tools.registry import TOOL_DEFINITIONS, call_tool

router = APIRouter(prefix="/chat", tags=["chat"])

MAX_TOOL_HOPS = 4  # last hop always forces a plain-text answer (see below)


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

    reply_text = ""
    last_content = ""

    try:
        for hop in range(MAX_TOOL_HOPS):
            # On the final hop, don't offer tools — force the model to answer
            # in plain text using whatever tool results it already has.
            offer_tools = TOOL_DEFINITIONS if hop < MAX_TOOL_HOPS - 1 else None
            call_messages = messages
            if offer_tools is None:
                call_messages = messages + [
                    {
                        "role": "system",
                        "content": (
                            "Tools are no longer available. Respond to the user now in "
                            "plain natural language only, based on the tool results above. "
                            "Do not write function call syntax or pseudo-code — just answer normally."
                        ),
                    }
                ]

            assistant_message = await chat_completion(call_messages, temperature=0.3, tools=offer_tools)
            messages.append(assistant_message)

            if assistant_message.get("content"):
                last_content = assistant_message["content"]

            tool_calls = assistant_message.get("tool_calls")
            if not tool_calls:
                content = assistant_message.get("content") or ""
                if content.strip().startswith("<function="):
                    content = "Done."
                reply_text = content
                break

            for tc in tool_calls:
                fn_name = tc["function"]["name"]
                try:
                    fn_args = json.loads(tc["function"]["arguments"] or "{}")
                    if not isinstance(fn_args, dict):
                        fn_args = {}
                except json.JSONDecodeError:
                    fn_args = {}

                result = await call_tool(fn_name, fn_args)
                print(f"[tool hop {hop}] {fn_name}({fn_args}) -> {result[:200]}")

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "name": fn_name,
                        "content": result,
                    }
                )
        else:
            # hit MAX_TOOL_HOPS without a clean finish — use last known content
            # instead of a dead-end message so the user still gets something useful
            reply_text = last_content or "I couldn't finish that after several tool calls — try rephrasing."

    except RuntimeError as e:
        if "rate_limit" in str(e) or "429" in str(e):
            reply_text = "I'm getting rate-limited right now — give it about 10-15 seconds and try again."
        else:
            reply_text = "Something went wrong on my end — try again in a moment."
        print(f"[chat error] {e}")

    log_message("user", req.message)
    log_message("assistant", reply_text)

    background_tasks.add_task(extract_facts, req.message, reply_text)

    return ChatResponse(reply=reply_text)