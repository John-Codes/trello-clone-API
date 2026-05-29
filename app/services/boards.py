from fastapi import HTTPException

from app.constants import APP_NAME, BOARD_TYPE
from app.schemas.board import BoardCreate, BoardUpdate
from app.services import projects
from app.services.base import base_record, require_app, update_record
from app.store import store


async def create(payload: BoardCreate) -> dict:
    await projects.get(payload.project_id)
    record = base_record(BOARD_TYPE) | payload.model_dump()
    return await store.create(record)


async def list_all(project_id: str | None, limit: int, skip: int) -> list[dict]:
    params = {"record_type": BOARD_TYPE, "limit": limit, "skip": skip, "sort": "-_id"}
    records = [item for item in await store.list(params) if item.get("app") == APP_NAME]
    if project_id:
        records = [item for item in records if item.get("project_id") == project_id]
    return records


async def get(board_id: str) -> dict:
    return require_app(await store.get(board_id), BOARD_TYPE)


async def update(board_id: str, payload: BoardUpdate) -> dict:
    await get(board_id)
    changes = update_record(payload.model_dump())
    return require_app(await store.update(board_id, changes), BOARD_TYPE)


async def delete(board_id: str) -> None:
    from app.services import tasks

    await get(board_id)
    for task in await tasks.list_all(board_id, limit=500, skip=0):
        await tasks.delete(task["id"])
    await store.delete(board_id)


async def require_board(board_id: str) -> None:
    if not await get(board_id):
        raise HTTPException(status_code=404, detail="Board not found")
