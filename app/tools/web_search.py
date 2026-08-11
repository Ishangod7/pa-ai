"""
Web search tool — uses Tavily (free tier, built for LLM agents, simpler
than wiring raw Google/Bing search). Get a free key at tavily.com.
"""
import os
import httpx


async def web_search(query: str) -> str:
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        return "Web search is not configured (missing TAVILY_API_KEY)."

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(
            "https://api.tavily.com/search",
            json={
                "api_key": api_key,
                "query": query,
                "max_results": 5,
                "search_depth": "basic",
            },
        )
        resp.raise_for_status()
        data = resp.json()

    results = data.get("results", [])
    if not results:
        return "No results found."

    lines = []
    for r in results:
        lines.append(f"- {r.get('title', '')}: {r.get('content', '')[:200]} ({r.get('url', '')})")
    return "\n".join(lines)