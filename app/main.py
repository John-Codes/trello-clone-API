from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.config import get_settings
from app.routes import boards, health, projects, tasks
from app.security import ApiKeyMiddleware


settings = get_settings()
origins = [item.strip() for item in settings.allowed_origins.split(",") if item.strip()]
hosts = [item.strip() for item in settings.allowed_hosts.split(",") if item.strip()]

app = FastAPI(
    title="Solo Trello Clone API",
    description="Projects, boards, and tasks backed by a shared Mongo store API.",
    version="1.0.0",
)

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
