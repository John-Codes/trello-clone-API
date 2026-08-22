from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app.config import get_settings
from app.agent_friendly_xml_tool_endpoints import router as agent_friendly_xml_router
from app.logging import RequestLogMiddleware, logger
from app.routes import boards, health, projects, tasks
from app.security import ApiKeyMiddleware


settings = get_settings()
origins = [item.strip() for item in settings.allowed_origins.split(",") if item.strip()]
hosts = [item.strip() for item in settings.allowed_hosts.split(",") if item.strip()]
allow_all_origins = "*" in origins
logger.info(
    "app.config mongo_uri=%s db_name=%s workspace_id=%s request_timeout=%s api_key_configured=%s allowed_origins=%s allowed_hosts=%s",
    settings.mongo_uri[:50] + "..." if settings.mongo_uri else "NOT_SET",
    settings.db_name,
    settings.workspace_id,
    settings.request_timeout,
    bool(settings.api_key),
    origins or ["*"],
    hosts or ["*"],
)

app = FastAPI(
    title="Solo Trello Clone API",
    summary="Small Trello-style API for projects, boards, tasks, and todos.",
    description=(
        "Use this API to keep lightweight board state for solo apps and AI agents. "
        "Start with `POST /projects`, then create boards, tasks, and task todos. "
        "`/ping` checks this app only; `/health` checks MongoDB connectivity."
    ),
    version="1.1.0",
)

app.add_middleware(RequestLogMiddleware)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=hosts or ["*"])
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=not allow_all_origins,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["content-type", "x-api-key", "x-request-id"],
)
app.add_middleware(ApiKeyMiddleware)

app.include_router(health.router)
app.include_router(agent_friendly_xml_router)
app.include_router(projects.router)
app.include_router(boards.router)
app.include_router(tasks.router)