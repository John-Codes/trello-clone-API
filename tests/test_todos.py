import asyncio
import unittest
from unittest.mock import AsyncMock, patch

from app.schemas.task import TaskCreate, TodoCreate, TodoUpdate
from app.services import tasks, todos


TASK = {"id": "task1", "app": "trello_clone_api", "record_type": "trello_task"}


class TodoTests(unittest.TestCase):
    def test_task_create_defaults_todos(self):
        payload = TaskCreate(board_id="board1", title="Card")

        async def run():
            with patch.object(tasks.boards, "require_board", AsyncMock()):
                with patch.object(tasks.store, "create", AsyncMock()) as create:
                    create.return_value = {"id": "task1"}
                    await tasks.create(payload)
                    return create.call_args.args[0]

        self.assertEqual(asyncio.run(run())["todos"], [])

    def test_add_todo_sets_timestamps(self):
        async def run():
            with patch.object(tasks, "get", AsyncMock(return_value=TASK)):
                with patch.object(tasks.store, "update", AsyncMock()):
                    return await todos.add("task1", TodoCreate(title="Check"))

        todo = asyncio.run(run())

        self.assertEqual(todo["title"], "Check")
        self.assertIn("id", todo)
        self.assertIn("created_at", todo)
        self.assertIsNone(todo["done_at"])

    def test_done_and_reopen_todo(self):
        item = {"id": "todo1", "title": "Check", "done_at": None}
        task = TASK | {"todos": [item]}

        async def run(done):
            with patch.object(tasks, "get", AsyncMock(return_value=task)):
                with patch.object(tasks.store, "update", AsyncMock()):
                    return await todos.update("task1", "todo1", TodoUpdate(done=done))

        self.assertIsNotNone(asyncio.run(run(True))["done_at"])
        self.assertIsNone(asyncio.run(run(False))["done_at"])

    def test_delete_todo_keeps_others(self):
        task = TASK | {"todos": [{"id": "a"}, {"id": "b"}]}

        async def run():
            with patch.object(tasks, "get", AsyncMock(return_value=task)):
                with patch.object(tasks.store, "update", AsyncMock()) as update:
                    await todos.delete("task1", "a")
                    return update.call_args.args[1]["todos"]

        self.assertEqual(asyncio.run(run()), [{"id": "b"}])


if __name__ == "__main__":
    unittest.main()
