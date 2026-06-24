from fastapi import HTTPException

from app.agent_friendly_xml_tool_endpoints.payloads import (
    board_create,
    board_update,
    project_create,
    project_update,
    required,
    task_create,
    task_update,
    todo_create,
    todo_update,
)
from app.agent_friendly_xml_tool_endpoints.delete_confirmation import require_confirm_delete
from app.agent_friendly_xml_tool_endpoints.tool_catalog import MENU
from app.agent_friendly_xml_tool_endpoints.xml_body import parse_xml_child_tags
from app.agent_friendly_xml_tool_endpoints.xml_result import error, ok, status_error, xml_result
from app.routes.health import health_check, ping
from app.services import boards, projects, tasks, todos


async def run_trello_clone_agent_friendly_xml(body: str) -> str:
    data, parse_error = parse_xml_child_tags(body)
    if parse_error:
        return xml_result(parse_error)
    try:
        response = await run_action(data.get("action", "menu"), data)
    except HTTPException as exc:
        response = status_error(exc.status_code, exc.detail)
    except ValueError as exc:
        response = error("invalid_request", str(exc))
    return xml_result(response)


async def run_action(action: str, data: dict):
    if action == "menu":
        return ok(MENU)
    if action == "health":
        return ok({"ping": await ping(), "health": await health_check()})
    if action == "list_projects":
        return ok(await projects.list_all(int(data.get("limit", 50)), int(data.get("skip", 0))))
    if action == "create_project":
        return ok(await projects.create(project_create(data)))
    if action == "get_project":
        return ok(await projects.get(required(data, "project_id")))
    if action == "update_project":
        return ok(await projects.update(required(data, "project_id"), project_update(data)))
    if action == "delete_project":
        require_confirm_delete(data)
        await projects.delete(required(data, "project_id"))
        return ok({"status_code": 204})
    return await run_board_task_or_todo_action(action, data)


async def run_board_task_or_todo_action(action: str, data: dict):
    if action == "list_boards":
        return ok(await boards.list_all(data.get("project_id") or None, int(data.get("limit", 50)), int(data.get("skip", 0))))
    if action == "create_board":
        return ok(await boards.create(board_create(data)))
    if action == "get_board":
        return ok(await boards.get(required(data, "board_id")))
    if action == "update_board":
        return ok(await boards.update(required(data, "board_id"), board_update(data)))
    if action == "delete_board":
        require_confirm_delete(data)
        await boards.delete(required(data, "board_id"))
        return ok({"status_code": 204})
    return await run_task_or_todo_action(action, data)


async def run_task_or_todo_action(action: str, data: dict):
    if action == "list_tasks":
        return ok(await tasks.list_all(data.get("board_id") or None, int(data.get("limit", 100)), int(data.get("skip", 0))))
    if action == "create_task":
        return ok(await tasks.create(task_create(data)))
    if action == "get_task":
        return ok(await tasks.get(required(data, "task_id")))
    if action == "update_task":
        return ok(await tasks.update(required(data, "task_id"), task_update(data)))
    if action == "delete_task":
        require_confirm_delete(data)
        await tasks.delete(required(data, "task_id"))
        return ok({"status_code": 204})
    return await run_todo_action(action, data)


async def run_todo_action(action: str, data: dict):
    if action == "add_todo":
        return ok(await todos.add(required(data, "task_id"), todo_create(data)))
    if action == "update_todo":
        return ok(await todos.update(required(data, "task_id"), required(data, "todo_id"), todo_update(data)))
    if action == "delete_todo":
        require_confirm_delete(data)
        await todos.delete(required(data, "task_id"), required(data, "todo_id"))
        return ok({"status_code": 204})
    raise ValueError(f"Unknown action: {action}")
