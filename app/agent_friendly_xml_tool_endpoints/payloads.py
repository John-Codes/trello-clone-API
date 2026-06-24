from app.schemas.board import BoardCreate, BoardUpdate
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.schemas.task import TaskCreate, TaskUpdate, TodoCreate, TodoUpdate


PROJECT_FIELDS = {"name", "description"}
BOARD_CREATE_FIELDS = {"project_id", "name", "description"}
BOARD_UPDATE_FIELDS = {"name", "description"}
TASK_FIELDS = {
    "board_id",
    "title",
    "description",
    "status",
    "priority",
    "order",
    "due_at",
    "agent_model_name",
    "agent_model_instance",
    "agent_assigned_at",
}
TODO_CREATE_FIELDS = {"title"}
TODO_UPDATE_FIELDS = {"title", "done"}


def project_create(data):
    return ProjectCreate(**pick(data, PROJECT_FIELDS))


def project_update(data):
    return ProjectUpdate(**pick(data, PROJECT_FIELDS))


def board_create(data):
    return BoardCreate(**pick(data, BOARD_CREATE_FIELDS))


def board_update(data):
    return BoardUpdate(**pick(data, BOARD_UPDATE_FIELDS))


def task_create(data):
    return TaskCreate(**coerce_numbers(pick(data, TASK_FIELDS)))


def task_update(data):
    return TaskUpdate(**coerce_numbers(pick(data, TASK_FIELDS)))


def todo_create(data):
    return TodoCreate(**pick(data, TODO_CREATE_FIELDS))


def todo_update(data):
    payload = pick(data, TODO_UPDATE_FIELDS)
    if "done" in payload:
        payload["done"] = truthy(payload["done"])
    return TodoUpdate(**payload)


def pick(data, fields):
    return {key: data[key] for key in fields if key in data and data[key] != ""}


def required(data, key):
    value = data.get(key, "").strip()
    if not value:
        raise ValueError(f"Missing required tag: {key}")
    return value


def coerce_numbers(payload):
    for key in ("priority", "order"):
        if key in payload:
            payload[key] = int(payload[key])
    return payload


def truthy(value):
    return str(value).lower() in {"1", "true", "yes", "on"}
