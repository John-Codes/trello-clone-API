from fastapi import HTTPException

from app.constants import APP_NAME, TASK_TYPE
from app.schemas.task import TaskCreate, TaskUpdate
from app.services import boards
from app.services.base import require_app
from app.data import get_trello_crud
from app.time import utc_now


async def create(payload: TaskCreate) -> dict:
    await boards.require_board(payload.board_id)
    crud = await get_trello_crud()
    return await crud.create_task(payload.model_dump(mode="json"))


async def list_all(board_id: str | None, limit: int, skip: int) -> list[dict]:
    crud = await get_trello_crud()
    return await crud.list_tasks(board_id, limit, skip)


async def get(task_id: str) -> dict:
    crud = await get_trello_crud()
    return require_app(await crud.get_task(task_id), TASK_TYPE)


async def update(task_id: str, payload: TaskUpdate) -> dict:
    current = await get(task_id)
    data = payload.model_dump(mode="json")
    changes = {key: value for key, value in data.items() if value is not None}
    clearable = {"agent_model_name", "agent_model_instance", "agent_assigned_at"}
    for field in clearable:
        if field in payload.model_fields_set and data[field] is None:
            changes[field] = None
    if not changes:
        raise HTTPException(status_code=400, detail="No fields to update")
    now = utc_now()
    changes["updated_at"] = now
    status_changed = (
        "status" in payload.model_fields_set
        and data["status"] is not None
        and data["status"] != current.get("status")
    )
    board_changed = (
        "board_id" in payload.model_fields_set
        and data["board_id"] is not None
        and data["board_id"] != current.get("board_id")
    )
    if status_changed or board_changed:
        changes["list_entered_at"] = now
    if changes.get("board_id") is not None:
        await boards.require_board(changes["board_id"])
    crud = await get_trello_crud()
    return require_app(await crud.update_task(task_id, changes), TASK_TYPE)


async def delete(task_id: str) -> None:
    await get(task_id)
    crud = await get_trello_crud()
    await crud.delete_task(task_id)