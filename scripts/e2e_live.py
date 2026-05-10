import json
from os import getenv
from time import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen


BASE_URL = getenv("E2E_BASE_URL", "http://127.0.0.1:8000")
API_KEY = getenv("E2E_API_KEY")


def request(method: str, path: str, body: dict | None = None, allow_error=False):
    data = json.dumps(body).encode() if body else None
    req = Request(BASE_URL + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if API_KEY:
        req.add_header("x-api-key", API_KEY)
    try:
        with urlopen(req, timeout=30) as response:
            raw = response.read().decode()
            return response.status, json.loads(raw) if raw else None
    except HTTPError as exc:
        detail = exc.read().decode()
        if allow_error:
            return exc.code, json.loads(detail) if detail else None
        raise RuntimeError(f"{method} {path} failed: {exc.code} {detail}") from exc


def assert_status(status: int, expected: int) -> None:
    if status != expected:
        raise AssertionError(f"Expected {expected}, got {status}")


def verify_cleanup(ids: dict[str, str]) -> None:
    for kind, item_id in ids.items():
        status, _ = request("GET", f"/{kind}s/{item_id}", allow_error=True)
        assert_status(status, 404)


def main() -> None:
    ids: dict[str, str] = {}
    suffix = int(time())

    try:
        status, health = request("GET", "/health")
        assert_status(status, 200)
        assert health["store"]["database"] == "connected"

        status, project = request("POST", "/projects", {"name": f"E2E {suffix}"})
        assert_status(status, 201)
        ids["project"] = project["id"]
        assert project["record_type"] == "trello_project"

        board_body = {"project_id": project["id"], "name": "Flow Board"}
        status, board = request("POST", "/boards", board_body)
        assert_status(status, 201)
        ids["board"] = board["id"]
        assert board["project_id"] == project["id"]

        task_body = {"board_id": board["id"], "title": "Prove e2e works"}
        status, task = request("POST", "/tasks", task_body)
        assert_status(status, 201)
        ids["task"] = task["id"]
        assert task["status"] == "todo"
        assert task["todos"] == []

        status, todo = request("POST", f"/tasks/{task['id']}/todos", {"title": "Check"})
        assert_status(status, 201)
        assert todo["created_at"]
        assert todo["done_at"] is None

        todo_path = f"/tasks/{task['id']}/todos/{todo['id']}"
        status, todo = request("PATCH", todo_path, {"done": True})
        assert_status(status, 200)
        assert todo["done_at"]

        status, updated = request("PATCH", f"/tasks/{task['id']}", {"status": "done"})
        assert_status(status, 200)
        assert updated["status"] == "done"
        assert updated["todos"][0]["done_at"]

        status, tasks = request("GET", f"/tasks?board_id={board['id']}")
        assert_status(status, 200)
        found = next(item for item in tasks if item["id"] == task["id"])
        assert found["todos"][0]["created_at"]

        print(json.dumps({"ok": True, "created": ids}, indent=2))
    finally:
        for kind in ("task", "board", "project"):
            if kind in ids:
                request("DELETE", f"/{kind}s/{ids[kind]}")
        verify_cleanup(ids)


if __name__ == "__main__":
    main()
