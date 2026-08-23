# mongodb-crud

Generic multi-tenant CRUD helpers for [MongoDB Atlas](https://www.mongodb.com/atlas) in Python.

Makes it easy to store, read, update and delete documents in MongoDB with automatic
`workspace_id` / `user_id` scoping — so different tenants can never read each other's data.

## Install

```bash
pip install mongodb-crud
```

## Quick start

```python
import asyncio
from mongodb_crud import MongoCRUD

async def main():
    crud = await MongoCRUD.connect(
        "mongodb+srv://user:pass@cluster0.mongodb.net/?retryWrites=true&w=majority",
        db_name="myapp",
    )

    # scoped write — workspace_id (and optional user_id) injected automatically
    doc_id = await crud.insert_one(
        "subscribers",
        {"email": "a@b.co", "source": "landing"},
        workspace_id="tenant1",
        user_id="user_42",
    )

    # scoped reads never cross tenants
    doc = await crud.find_one(
        "subscribers", workspace_id="tenant1", filter={"email": "a@b.co"}
    )

    docs = await crud.find(
        "subscribers",
        workspace_id="tenant1",
        limit=50,
        sort="-created_at",
    )

    await crud.ensure_tenant_indexes("subscribers")
    crud.close()

asyncio.run(main())
```

## Features

- Async-first, built on [Motor](https://motor.readthedocs.io/).
- Multi-tenant by default: `insert_one`, `insert_many`, `find_one`, `find`,
  `count`, `update_one`, `update_many`, `delete_one`, `delete_many`, `aggregate`.
- Documents returned with `_id` converted to a string `id` field.
- `aggregate()` auto-prefixes a `$match` on `workspace_id` (+ optional `user_id`).
- `ensure_tenant_indexes()` sets up standard scoping indexes.
- No HTTP layer, no environment variables, no secrets — pass the connection
  string yourself.

## Requirements

- Python 3.9+

## License

MIT
