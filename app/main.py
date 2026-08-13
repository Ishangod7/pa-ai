from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from app.routers import chat, activity

BANNER = r"""
██████╗  █████╗       █████╗ ██╗
██╔══██╗██╔══██╗     ██╔══██╗██║
██████╔╝███████║     ███████║██║
██╔═══╝ ██╔══██║     ██╔══██║██║
██║     ██║  ██║     ██║  ██║██║
╚═╝     ╚═╝  ╚═╝     ╚═╝  ╚═╝╚═╝
   Ishan's second brain — online
"""

app = FastAPI(title="PA AI — second brain")

app.include_router(chat.router)
app.include_router(activity.router)


@app.on_event("startup")
async def show_banner() -> None:
    print(BANNER)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}