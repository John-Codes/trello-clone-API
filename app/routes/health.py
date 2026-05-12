from fastapi import APIRouter

from app.store import store


router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    upstream = await store.health()
    return {"status": "healthy", "store": upstream}


@router.get("/ping")
async def ping():
    return {"status": "ok", "service": "trello_clone_api"}
