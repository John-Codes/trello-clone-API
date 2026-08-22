from fastapi import HTTPException

from app.constants import APP_NAME, BOARD_TYPE
from app.schemas.board import BoardCreate, BoardUpdate
from app.services import projects
from app.services.base import require_app, update_record
from app.data import get_trello_crud


async def create(payload: BoardCreate) -> dict:
    await projects.get(payload.project_id)
    crud = await get_trello_crud()
    return await crud.create_board(payload.model_dump())


async def list_all(project_id: str | None, limit: int, skip: int) -> list[dict]:
    crud = await get_trello_crud()
    return await crud.list_boards(project_id, limit, skip)


async def get(board_id: str) -> dict:
    crud = await get_trello_crud()
    return require_app(await crud.get_board(board_id), BOARD_TYPE)


async def update(board_id: str, payload: BoardUpdate) -> dict:
    await get(board_id)
    changes = update_record(payload.model_dump())
    crud = await get_trello_crud()
    return require_app(await crud.update_board(board_id, changes), BOARD_TYPE)


async def delete(board_id: str) -> None:
    from app.services import tasks

    await get(board_id)
    for task in await tasks.list_all(board_id, limit=500, skip=0):
        await tasks.delete(task["id"])
    crud = await get_trello_crud()
    await crud.delete_board(board_id)


async def require_board(board_id: str) -> None:
    if not await get(board_id):
        raise HTTPException(status_code=404, detail="Board not found")