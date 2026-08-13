"""
Multi-provider LLM client. Tries providers in LLM_PROVIDER_ORDER, falls
through to the next on failure — same pattern as Warden/CodePilot.
"""
import os
import httpx

PROVIDERS = {
    "groq": {
        "url": "https://api.groq.com/openai/v1/chat/completions",
        "key_env": "GROQ_API_KEY",
        "model": "llama-3.1-8b-instant",
    },
    "nvidia": {
        "url": "https://integrate.api.nvidia.com/v1/chat/completions",
        "key_env": "NVIDIA_NIM_API_KEY",
        "model": "meta/llama-3.1-70b-instruct",
    },
}


def _provider_order() -> list[str]:
    raw = os.environ.get("LLM_PROVIDER_ORDER", "groq,nvidia")
    return [p.strip() for p in raw.split(",") if p.strip()]


async def chat_completion(
    messages: list[dict],
    temperature: float = 0.7,
    tools: list[dict] | None = None,
) -> dict:
    """
    Returns the raw assistant message dict (content + optional tool_calls),
    so the caller can inspect whether the model wants to call a tool.
    """
    last_error: Exception | None = None

    for provider_name in _provider_order():
        cfg = PROVIDERS.get(provider_name)
        if not cfg:
            continue
        api_key = os.environ.get(cfg["key_env"])
        if not api_key:
            continue
        api_key = api_key.strip()

        payload = {
            "model": cfg["model"],
            "messages": messages,
            "temperature": temperature,
        }
        if tools:
            payload["tools"] = tools

        # Tool-calling models occasionally emit malformed function-call
        # syntax (Groq's tool_use_failed). Retry a couple times before
        # falling through to the next provider.
        for attempt in range(3):
            try:
                async with httpx.AsyncClient(timeout=30.0) as client:
                    resp = await client.post(
                        cfg["url"],
                        headers={"Authorization": f"Bearer {api_key}"},
                        json=payload,
                    )
                    if resp.status_code >= 400:
                        raise RuntimeError(f"{provider_name} {resp.status_code}: {resp.text[:500]}")
                    data = resp.json()
                    return data["choices"][0]["message"]
            except Exception as e:  # noqa: BLE001 — deliberately broad, we retry/fall through
                last_error = e
                if "tool_use_failed" in str(e) and attempt < 2:
                    continue
                break

    raise RuntimeError(f"All LLM providers failed. Last error: {last_error}")