from app.constants import APP_NAME, PROJECT_TYPE
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.services.base import require_app, update_record
from app.data import get_trello_crud


async def create(payload: ProjectCreate) -> dict:
    crud = await get_trello_crud()
    return await crud.create_project(payload.model_dump())


async def list_all(limit: int, skip: int) -> list[dict]:
    crud = await get_trello_crud()
    return await crud.list_projects(limit, skip)


async def get(project_id: str) -> dict:
    crud = await get_trello_crud()
    return require_app(await crud.get_project(project_id), PROJECT_TYPE)


async def update(project_id: str, payload: ProjectUpdate) -> dict:
    await get(project_id)
    changes = update_record(payload.model_dump())
    crud = await get_trello_crud()
    return require_app(await crud.update_project(project_id, changes), PROJECT_TYPE)


async def delete(project_id: str) -> None:
    from app.services import boards

    await get(project_id)
    for board in await boards.list_all(project_id, limit=200, skip=0):
        await boards.delete(board["id"])
    crud = await get_trello_crud()
    await crud.delete_project(project_id)