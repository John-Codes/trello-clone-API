from app.constants import APP_NAME, TASK_TYPE
from app.schemas.task import TaskCreate, TaskUpdate
from app.services import boards
from app.services.base import base_record, require_app, update_record
from app.store import store


async def create(payload: TaskCreate) -> dict:
    await boards.require_board(payload.board_id)
    record = base_record(TASK_TYPE) | payload.model_dump(mode="json")
    record["todos"] = []
    return await store.create(record)


async def list_all(board_id: str | None, limit: int, skip: int) -> list[dict]:
    params = {"record_type": TASK_TYPE, "limit": limit, "skip": skip, "sort": "-_id"}
    records = [item for item in await store.list(params) if item.get("app") == APP_NAME]
    if board_id:
        records = [item for item in records if item.get("board_id") == board_id]
    return sorted(records, key=lambda item: (item.get("order", 0), item.get("id", "")))


async def get(task_id: str) -> dict:
    return require_app(await store.get(task_id), TASK_TYPE)


async def update(task_id: str, payload: TaskUpdate) -> dict:
    await get(task_id)
    changes = update_record(payload.model_dump(mode="json"))
    return require_app(await store.update(task_id, changes), TASK_TYPE)


async def delete(task_id: str) -> None:
    await get(task_id)
    await store.delete(task_id)
