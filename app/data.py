"""Direct MongoDB access using mongodb-crud library, preserving exact data structures."""

from typing import Optional
from bson import ObjectId

from mongodb_crud import MongoCRUD

from app.config import get_settings
from app.constants import APP_NAME, SCHEMA_VERSION, PROJECT_TYPE, BOARD_TYPE, TASK_TYPE
from app.time import utc_now


class TrelloCRUD:
    def __init__(self):
        settings = get_settings()
        self.crud = MongoCRUD(
            settings.mongo_uri,
            settings.db_name,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000,
            socketTimeoutMS=10000,
        )
        self.workspace_id = settings.workspace_id

    def _base_record(self, record_type: str) -> dict:
        stamp = utc_now()
        return {
            "workspace_id": self.workspace_id,
            "app": APP_NAME,
            "record_type": record_type,
            "schema_version": SCHEMA_VERSION,
            "created_at": stamp,
            "updated_at": stamp,
        }

    def _id_filter(self, id_str: str) -> dict:
        """Convert string ID to ObjectId for MongoDB _id queries."""
        try:
            return {"_id": ObjectId(id_str)}
        except Exception:
            return {"_id": id_str}

    def _merge_id_filter(self, id_str: str, extra_filter: dict) -> dict:
        """Merge ID filter with extra filters."""
        filter = self._id_filter(id_str)
        filter.update(extra_filter)
        return filter

    # ---- Projects (collection: trello_projects) ----
    async def create_project(self, payload: dict) -> dict:
        record = self._base_record(PROJECT_TYPE) | payload
        _id = await self.crud.insert_one("trello_projects", record, self.workspace_id)
        return await self.get_project(_id)

    async def list_projects(self, limit: int = 50, skip: int = 0) -> list:
        return await self.crud.find(
            "trello_projects", self.workspace_id,
            filter={"app": APP_NAME, "record_type": PROJECT_TYPE},
            limit=limit, skip=skip, sort="-created_at"
        )

    async def get_project(self, project_id: str) -> Optional[dict]:
        return await self.crud.find_one(
            "trello_projects", self.workspace_id,
            filter=self._merge_id_filter(project_id, {"app": APP_NAME})
        )

    async def update_project(self, project_id: str, changes: dict) -> Optional[dict]:
        changes["updated_at"] = utc_now()
        await self.crud.update_one(
            "trello_projects", self.workspace_id,
            filter=self._merge_id_filter(project_id, {"app": APP_NAME}),
            update={"$set": changes}
        )
        return await self.get_project(project_id)

    async def delete_project(self, project_id: str) -> None:
        await self.crud.delete_one(
            "trello_projects", self.workspace_id,
            filter=self._merge_id_filter(project_id, {"app": APP_NAME})
        )

    # ---- Boards (collection: trello_boards) ----
    async def create_board(self, payload: dict) -> dict:
        record = self._base_record(BOARD_TYPE) | payload
        _id = await self.crud.insert_one("trello_boards", record, self.workspace_id)
        return await self.get_board(_id)

    async def list_boards(self, project_id: Optional[str], limit: int, skip: int) -> list:
        filter = {"app": APP_NAME, "record_type": BOARD_TYPE}
        if project_id:
            filter["project_id"] = project_id
        return await self.crud.find(
            "trello_boards", self.workspace_id,
            filter=filter, limit=limit, skip=skip, sort="-created_at"
        )

    async def get_board(self, board_id: str) -> Optional[dict]:
        return await self.crud.find_one(
            "trello_boards", self.workspace_id,
            filter=self._merge_id_filter(board_id, {"app": APP_NAME})
        )

    async def update_board(self, board_id: str, changes: dict) -> Optional[dict]:
        changes["updated_at"] = utc_now()
        await self.crud.update_one(
            "trello_boards", self.workspace_id,
            filter=self._merge_id_filter(board_id, {"app": APP_NAME}),
            update={"$set": changes}
        )
        return await self.get_board(board_id)

    async def delete_board(self, board_id: str) -> None:
        await self.crud.delete_one(
            "trello_boards", self.workspace_id,
            filter=self._merge_id_filter(board_id, {"app": APP_NAME})
        )

    # ---- Tasks (collection: trello_tasks) ----
    async def create_task(self, payload: dict) -> dict:
        record = self._base_record(TASK_TYPE) | payload
        record["list_entered_at"] = record["created_at"]
        record["todos"] = []
        _id = await self.crud.insert_one("trello_tasks", record, self.workspace_id)
        return await self.get_task(_id)

    async def list_tasks(self, board_id: Optional[str], limit: int, skip: int) -> list:
        filter = {"app": APP_NAME, "record_type": TASK_TYPE}
        if board_id:
            filter["board_id"] = board_id
        tasks = await self.crud.find(
            "trello_tasks", self.workspace_id,
            filter=filter, limit=limit, skip=skip, sort="-created_at"
        )
        return sorted(tasks, key=lambda t: (t.get("order", 0), t.get("id", "")))

    async def get_task(self, task_id: str) -> Optional[dict]:
        return await self.crud.find_one(
            "trello_tasks", self.workspace_id,
            filter=self._merge_id_filter(task_id, {"app": APP_NAME})
        )

    async def update_task(self, task_id: str, changes: dict) -> Optional[dict]:
        changes["updated_at"] = utc_now()
        await self.crud.update_one(
            "trello_tasks", self.workspace_id,
            filter=self._merge_id_filter(task_id, {"app": APP_NAME}),
            update={"$set": changes}
        )
        return await self.get_task(task_id)

    async def update_task_todos(self, task_id: str, todos: list) -> Optional[dict]:
        await self.crud.update_one(
            "trello_tasks", self.workspace_id,
            filter=self._merge_id_filter(task_id, {"app": APP_NAME}),
            update={"$set": {"todos": todos, "updated_at": utc_now()}}
        )
        return await self.get_task(task_id)

    async def delete_task(self, task_id: str) -> None:
        await self.crud.delete_one(
            "trello_tasks", self.workspace_id,
            filter=self._merge_id_filter(task_id, {"app": APP_NAME})
        )

    async def close(self):
        self.crud.close()


_trello_crud = None


async def get_trello_crud() -> TrelloCRUD:
    global _trello_crud
    if _trello_crud is None:
        _trello_crud = TrelloCRUD()
    return _trello_crud