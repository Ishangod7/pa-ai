from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from app.routers import chat, activity

app = FastAPI(title="PA AI — second brain")

app.include_router(chat.router)
app.include_router(activity.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
