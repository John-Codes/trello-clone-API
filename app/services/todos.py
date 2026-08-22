from uuid import uuid4

from fastapi import HTTPException

from app.schemas.task import TodoCreate, TodoUpdate
from app.services import tasks
from app.data import get_trello_crud
from app.time import utc_now


def _todos(task: dict) -> list[dict]:
    return list(task.get("todos") or [])


def _find(todos: list[dict], todo_id: str) -> dict:
    for todo in todos:
        if todo.get("id") == todo_id:
            return todo
    raise HTTPException(status_code=404, detail="Todo not found")


async def add(task_id: str, payload: TodoCreate) -> dict:
    task = await tasks.get(task_id)
    todos = _todos(task)
    todo = {
        "id": uuid4().hex,
        "title": payload.title,
        "created_at": utc_now(),
        "done_at": None,
    }
    todos.append(todo)
    crud = await get_trello_crud()
    await crud.update_task_todos(task_id, todos)
    return todo


async def update(task_id: str, todo_id: str, payload: TodoUpdate) -> dict:
    task = await tasks.get(task_id)
    todos = _todos(task)
    todo = _find(todos, todo_id)
    if payload.title is not None:
        todo["title"] = payload.title
    if payload.done is not None:
        todo["done_at"] = utc_now() if payload.done else None
    crud = await get_trello_crud()
    await crud.update_task_todos(task_id, todos)
    return todo


async def delete(task_id: str, todo_id: str) -> None:
    task = await tasks.get(task_id)
    todos = _todos(task)
    _find(todos, todo_id)
    kept = [todo for todo in todos if todo.get("id") != todo_id]
    crud = await get_trello_crud()
    await crud.update_task_todos(task_id, kept)