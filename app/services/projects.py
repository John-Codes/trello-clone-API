from app.constants import APP_NAME, PROJECT_TYPE
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.services.base import base_record, require_app, update_record
from app.store import store


async def create(payload: ProjectCreate) -> dict:
    record = base_record(PROJECT_TYPE) | payload.model_dump()
    return await store.create(record)


async def list_all(limit: int, skip: int) -> list[dict]:
    params = {"record_type": PROJECT_TYPE, "limit": limit, "skip": skip, "sort": "-_id"}
    return [item for item in await store.list(params) if item.get("app") == APP_NAME]


async def get(project_id: str) -> dict:
    return require_app(await store.get(project_id), PROJECT_TYPE)


async def update(project_id: str, payload: ProjectUpdate) -> dict:
    await get(project_id)
    changes = update_record(payload.model_dump())
    return require_app(await store.update(project_id, changes), PROJECT_TYPE)


async def delete(project_id: str) -> None:
    from app.services import boards

    await get(project_id)
    for board in await boards.list_all(project_id, limit=200, skip=0):
        await boards.delete(board["id"])
    await store.delete(project_id)
