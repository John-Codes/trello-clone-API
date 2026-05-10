from fastapi import APIRouter, Query, Response, status

from app.schemas.project import ProjectCreate, ProjectUpdate
from app.services import projects


router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_project(payload: ProjectCreate):
    return await projects.create(payload)


@router.get("")
async def list_projects(limit: int = Query(50, ge=1, le=200), skip: int = 0):
    return await projects.list_all(limit, skip)


@router.get("/{project_id}")
async def get_project(project_id: str):
    return await projects.get(project_id)


@router.patch("/{project_id}")
async def update_project(project_id: str, payload: ProjectUpdate):
    return await projects.update(project_id, payload)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(project_id: str):
    await projects.delete(project_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
