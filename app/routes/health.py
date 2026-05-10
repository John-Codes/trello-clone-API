from fastapi import APIRouter

from app.store import store


router = APIRouter(tags=["health"])


@router.get("/health")
@router.get("/ping")
async def health_check():
    upstream = await store.health()
    return {"status": "healthy", "store": upstream}
