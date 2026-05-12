from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.config import get_settings
from app.logging import RequestLogMiddleware
from app.routes import boards, health, projects, tasks
from app.security import ApiKeyMiddleware


settings = get_settings()
origins = [item.strip() for item in settings.allowed_origins.split(",") if item.strip()]
hosts = [item.strip() for item in settings.allowed_hosts.split(",") if item.strip()]

app = FastAPI(
    title="Solo Trello Clone API",
    summary="Small Trello-style API for projects, boards, tasks, and todos.",
    description=(
        "Use this API to keep lightweight board state for solo apps and AI agents. "
        "Start with `POST /projects`, then create boards, tasks, and task todos. "
        "`/ping` checks this app only; `/health` also checks the upstream Mongo store."
    ),
    version="1.1.0",
)

app.add_middleware(RequestLogMiddleware)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=hosts or ["*"])
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=bool(origins),
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["content-type", "x-api-key"],
)
app.add_middleware(ApiKeyMiddleware)

app.include_router(health.router)
app.include_router(projects.router)
app.include_router(boards.router)
app.include_router(tasks.router)
