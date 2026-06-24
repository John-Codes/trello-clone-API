# Solo Trello Clone API

Tiny Trello-style task state for solo founders, internal tools, dashboards, and
AI agents.

This is built for startup speed: simple REST JSON for apps, agent-friendly XML
for open-source LLMs, one obvious data model, and small files that are easy to
debug at 3 AM.

[Deploy on Railway](https://railway.com/new)

The Railway link opens a new project. Use the Docker image below and set
`STORE_API_URL` to your MongoDB Fast API URL.

## Why Use It

- Gives agents real project, board, task, and todo state.
- Keeps task state outside the LLM repo.
- Works with normal REST JSON clients.
- Adds an XML tool endpoint that small/open-source LLMs can call reliably.
- Uses a generic MongoDB Fast API backend, so apps do not touch Mongo directly.
- Keeps the MVP contract single-user and simple: no accounts, roles, JWTs, or
  workspace switching.
- Code is intentionally boring: clear names, feature folders, small files, and
  no clever framework ceremony.

## MVP Contract

SafePrevent v0 is single-user only. This API runs for one app/agent stack.
Stored records use `workspace_id="local"` internally and are tagged with:

```json
{
  "app": "trello_clone_api",
  "schema_version": 1,
  "record_type": "trello_task"
}
```

Record types are `trello_project`, `trello_board`, and `trello_task`.

## Storage

Default backing store:

```bash
https://mongodb-fast-api-latest-2.onrender.com
```

Override it with:

```env
STORE_API_URL=https://your-mongodb-fast-api.example.com
```

`/ping` checks only this API. `/health` checks this API and the upstream Mongo
store, returning the upstream store health payload.

## Agent-Friendly XML Install

Production tool URL:

```bash
https://safe-prevent-trello-clone-api-dev.onrender.com/tools/trello_clone_agent_friendly_xml
```

An agent host can discover the tool contract at runtime:

```bash
curl -s https://safe-prevent-trello-clone-api-dev.onrender.com/tools/trello_clone_agent_friendly_xml
curl -s https://safe-prevent-trello-clone-api-dev.onrender.com/tools/trello_clone_agent_friendly_xml/install
```

Run an XML tool call. The HTTP body is JSON, but the agent contract is XML in
the `body` field:

```bash
curl -s https://safe-prevent-trello-clone-api-dev.onrender.com/tools/trello_clone_agent_friendly_xml \
  -H 'Content-Type: application/json' \
  -d '{"body":"<action>health</action>"}'
```

Minimal LLM-side client:

```python
import requests

TRELLO_TOOL_URL = "https://safe-prevent-trello-clone-api-dev.onrender.com/tools/trello_clone_agent_friendly_xml"


def call_trello_xml(xml_body: str) -> str:
    response = requests.post(
        TRELLO_TOOL_URL,
        json={"body": xml_body},
        timeout=60,
    )
    response.raise_for_status()
    return response.text
```

Agent flow:

1. Call `<action>health</action>`.
2. Create a project and store the returned `project_id`.
3. Create a board with that `project_id` and store the returned `board_id`.
4. Create tasks with that `board_id` and store returned `task_id` values.
5. Add todos with `task_id` and store returned `todo_id` values.
6. Delete only when the user explicitly asks.

Create project:

```xml
<action>create_project</action>
<name>My Project</name>
<description>Optional description</description>
```

Create board:

```xml
<action>create_board</action>
<project_id>PROJECT_ID_HERE</project_id>
<name>Backlog</name>
```

Create task:

```xml
<action>create_task</action>
<board_id>BOARD_ID_HERE</board_id>
<title>Ship the MVP</title>
<description>Smallest useful version</description>
<priority>3</priority>
```

Add todo:

```xml
<action>add_todo</action>
<task_id>TASK_ID_HERE</task_id>
<title>Verify deploy</title>
```

Delete actions require explicit confirmation:

```xml
<action>delete_task</action>
<task_id>TASK_ID_HERE</task_id>
<confirm_delete>true</confirm_delete>
```

Response shape:

```xml
<trello_clone_result>
  <ok>true</ok>
  <body>...</body>
</trello_clone_result>
```

Agent XML actions: `health`, `list_projects`, `create_project`, `get_project`,
`update_project`, `delete_project`, `list_boards`, `create_board`, `get_board`,
`update_board`, `delete_board`, `list_tasks`, `create_task`, `get_task`,
`update_task`, `delete_task`, `add_todo`, `update_todo`, `delete_todo`.

## REST JSON

The normal app API stays JSON-first:

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/ping` | App liveness |
| `GET` | `/health` | App plus upstream store readiness |
| `POST` | `/projects` | Create a project |
| `GET` | `/projects` | List projects |
| `GET` | `/projects/{id}` | Get a project |
| `PATCH` | `/projects/{id}` | Update a project |
| `DELETE` | `/projects/{id}` | Delete a project and child boards/tasks |
| `POST` | `/boards` | Create a board |
| `GET` | `/boards?project_id=...` | List boards |
| `POST` | `/tasks` | Create a task |
| `GET` | `/tasks?board_id=...` | List tasks |
| `PATCH` | `/tasks/{id}` | Update a task |
| `POST` | `/tasks/{id}/todos` | Add a todo |
| `PATCH` | `/tasks/{id}/todos/{todo_id}` | Update/complete a todo |

## Local Setup

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
.venv/bin/python main.py
```

Docs run at `http://127.0.0.1:8003/docs`.

## Docker

Image:

```bash
efexzium/safe-prevent-trello-clone-api:dev
```

Run:

```bash
docker run -d \
  --name safe-prevent-trello-clone-api-dev \
  -p 8003:8003 \
  -e STORE_API_URL=https://mongodb-fast-api-latest-2.onrender.com \
  efexzium/safe-prevent-trello-clone-api:dev
```

Build and push:

```bash
docker build -t efexzium/safe-prevent-trello-clone-api:dev .
docker push efexzium/safe-prevent-trello-clone-api:dev
```

## Security

- `API_KEY` enables `x-api-key` auth for non-health endpoints.
- `ALLOWED_ORIGINS` limits browser clients by origin.
- The Docker image runs as a non-root user.

## Testing

Unit tests do not write to production:

```bash
python3 -m unittest discover -s tests -v
```

Live e2e creates temporary records, verifies the full flow, and deletes them:

```bash
E2E_BASE_URL=http://127.0.0.1:8003 python3 scripts/e2e_live.py
```

## Support

[Donate with PayPal](https://www.paypal.com/donate/?hosted_button_id=FZ9WS28696JQC)

Coffee link: add your Buy Me a Coffee or Ko-fi URL here.
