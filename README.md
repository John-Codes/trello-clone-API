# Solo Trello Clone API

A minimal Trello-style REST API for projects, boards, tasks, and task todos.

## SafePrevent v0 Contract

SafePrevent v0 is single-user only. This API runs for one local app instance.
There is no auth, no roles, no multi-user mode, no workspace switching, and no
setup endpoint. Stored records must include `workspace_id="local"` internally as
the silent v0 data standard.

This service is intentionally small and predictable: useful for solo-dev
Trello clone apps, internal tools, dashboards, and AI agents that need a
simple task board they can read and update through HTTP.

## Why This Exists

AI agents work better when their task state is explicit, structured, and easy
to mutate. This API gives agents and apps a clean board model without needing
to know MongoDB directly.

- Projects group work.
- Boards belong to projects.
- Tasks belong to boards.
- Todos live inside tasks with `created_at` and `done_at` timestamps.
- Records are namespaced for a shared generic Mongo store.

## Storage

The API uses this MongoDB Fast API as its backing store:

```bash
https://mongodb-fast-api-latest-2.onrender.com
```

Stored records are tagged to avoid conflicts:

```json
{
  "workspace_id": "local",
  "app": "trello_clone_api",
  "schema_version": 1,
  "record_type": "trello_task"
}
```

Record types are `trello_project`, `trello_board`, and `trello_task`.

## Local Setup

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
.venv/bin/python main.py
```

Docs run at `http://127.0.0.1:8003/docs` by default. Set `PORT` to override.

## Docker Image

```bash
efexzium/safe-prevent-trello-clone-api:dev
```

Build:

```bash
docker build -t safe-prevent-trello-clone-api:dev .
docker tag safe-prevent-trello-clone-api:dev efexzium/safe-prevent-trello-clone-api:dev
```

Run it for Flutter dev mode:

```bash
docker run -d \
  --name safe-prevent-trello-clone-api-dev \
  -p 8003:8003 \
  safe-prevent-trello-clone-api:dev
```

Health check:

```bash
curl -s http://127.0.0.1:8003/ping
```

Push:

```bash
docker push efexzium/safe-prevent-trello-clone-api:dev
```

## Security

- `API_KEY` enables `x-api-key` auth for non-health endpoints.
- `ALLOWED_ORIGINS` limits browser clients by origin.
- The Docker image runs as a non-root user.

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Check upstream store health |
| `POST` | `/projects` | Create a project |
| `GET` | `/projects` | List projects |
| `GET` | `/projects/{id}` | Get a project |
| `PATCH` | `/projects/{id}` | Update a project |
| `POST` | `/boards` | Create a board |
| `GET` | `/boards?project_id=...` | List boards |
| `POST` | `/tasks` | Create a task |
| `GET` | `/tasks?board_id=...` | List tasks |
| `PATCH` | `/tasks/{id}` | Update a task |
| `POST` | `/tasks/{id}/todos` | Add a todo |
| `PATCH` | `/tasks/{id}/todos/{todo_id}` | Update/complete a todo |

## Testing

Unit tests do not write to production:

```bash
python3 -m unittest discover -s tests -v
```

Live e2e creates temporary records, verifies the full flow, and deletes them:

```bash
python3 scripts/e2e_live.py
```
