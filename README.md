# PA AI — second brain (Phase 1)

Cloud-only personal assistant: memory + brain, no local execution needed.

## Setup

1. **Supabase**: create a project, run `schema.sql` in the SQL editor.
2. **Keys**: copy `.env.example` to `.env`, fill in Supabase URL/key + Groq/NVIDIA NIM keys.
3. **Install**:
   ```
   pip install -r requirements.txt
   ```
4. **Run locally**:
   ```
   uvicorn app.main:app --reload
   ```
5. **Test**:
   ```
   curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" -d '{"message":"hey"}'
   ```

## Deploy to Railway

1. Push this repo to GitHub.
2. New Railway project → deploy from GitHub repo.
3. Add all `.env` vars in Railway's Variables tab.
4. Railway auto-detects `railway.json` and runs uvicorn on the assigned port.

## What's here (Phase 1)

- `app/main.py` — FastAPI entrypoint
- `app/routers/chat.py` — main `/chat` endpoint: injects memory, runs a tool-calling loop (web search, todos), logs, extracts new facts in background
- `app/routers/activity.py` — `/activity` endpoint: track anything in progress (anime, shopping research, job hunt, courses, projects) and resume points
- `app/tools/` — tool definitions + dispatcher: `web_search` (Tavily), `todo_add`/`todo_list`/`todo_complete`
- `app/memory/` — Supabase-backed facts, episodes, messages, activity tracker, todos
- `app/llm/client.py` — multi-provider LLM client (Groq → NVIDIA NIM fallback)
- `schema.sql` — run this in Supabase first

## Ship test for Phase 1

- Tell it something ("I'm learning guitar"), start a new conversation, ask about it — it should recall without you repeating it.
- POST to `/activity` with something like `{"title": "One Piece", "category": "anime", "last_position": "Episode 143"}` or `{"title": "Laptop shopping", "category": "shopping", "last_position": "Shortlisted 3, comparing RAM"}`, then GET `/activity/{title}` later to confirm resume tracking works. GET `/activity/open` lists everything you're still mid-way through.

## Ship test for Phase 2

- "Add a todo to buy guitar strings" → should call `todo_add` and confirm.
- "What's on my todo list" → should call `todo_list` and return it.
- "Search the web for the latest iPhone price in India" → should call `web_search` and answer using results.

## Next (Phase 3)

Scheduled jobs (Railway cron), daily briefings via Telegram, proactive reminders from the activity tracker.