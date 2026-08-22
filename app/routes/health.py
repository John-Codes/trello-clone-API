from fastapi import APIRouter

from app.data import get_trello_crud


router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    crud = await get_trello_crud()
    upstream = await crud.crud.ping()
    return {"status": "healthy", "store": upstream}


@router.get("/ping")
async def ping():
    return {"status": "ok", "service": "trello_clone_api"}