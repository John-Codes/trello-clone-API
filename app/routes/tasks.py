from fastapi import APIRouter, Query, Response, status

from app.schemas.task import TaskCreate, TaskUpdate, TodoCreate, TodoUpdate
from app.services import tasks, todos


router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_task(payload: TaskCreate):
    return await tasks.create(payload)


@router.get("")
async def list_tasks(
    board_id: str | None = None,
    limit: int = Query(100, ge=1, le=500),
    skip: int = 0,
):
    return await tasks.list_all(board_id, limit, skip)


@router.get("/{task_id}")
async def get_task(task_id: str):
    return await tasks.get(task_id)


@router.patch("/{task_id}")
async def update_task(task_id: str, payload: TaskUpdate):
    return await tasks.update(task_id, payload)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: str):
    await tasks.delete(task_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{task_id}/todos", status_code=status.HTTP_201_CREATED)
async def add_todo(task_id: str, payload: TodoCreate):
    return await todos.add(task_id, payload)


@router.patch("/{task_id}/todos/{todo_id}")
async def update_todo(task_id: str, todo_id: str, payload: TodoUpdate):
    return await todos.update(task_id, todo_id, payload)


@router.delete("/{task_id}/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(task_id: str, todo_id: str):
    await todos.delete(task_id, todo_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
