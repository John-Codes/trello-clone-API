import asyncio
import unittest
from datetime import datetime, timezone
from unittest.mock import AsyncMock, patch

from app.schemas.task import TaskCreate, TaskUpdate, TodoCreate, TodoUpdate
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

    def test_task_create_persists_agent_metadata(self):
        assigned_at = datetime(2026, 5, 13, 16, 30, tzinfo=timezone.utc)
        payload = TaskCreate(
            board_id="board1",
            title="Card",
            agent_model_name="gpt-5.4-mini",
            agent_model_instance="gpt-5.4-mini-1",
            agent_assigned_at=assigned_at,
        )

        async def run():
            with patch.object(tasks.boards, "require_board", AsyncMock()):
                with patch.object(tasks.store, "create", AsyncMock()) as create:
                    create.return_value = {"id": "task1"}
                    await tasks.create(payload)
                    return create.call_args.args[0]

        record = asyncio.run(run())

        self.assertEqual(record["agent_model_name"], "gpt-5.4-mini")
        self.assertEqual(record["agent_model_instance"], "gpt-5.4-mini-1")
        self.assertEqual(record["agent_assigned_at"], "2026-05-13T16:30:00Z")

    def test_task_update_persists_agent_metadata(self):
        assigned_at = datetime(2026, 5, 13, 16, 45, tzinfo=timezone.utc)
        payload = TaskUpdate(
            agent_model_name="local-agent",
            agent_model_instance="local-agent-1",
            agent_assigned_at=assigned_at,
        )

        async def run():
            updated = TASK | payload.model_dump(mode="json", exclude_none=True)
            with patch.object(tasks, "get", AsyncMock(return_value=TASK)):
                with patch.object(tasks.store, "update", AsyncMock(return_value=updated)) as update:
                    await tasks.update("task1", payload)
                    return update.call_args.args[1]

        changes = asyncio.run(run())

        self.assertEqual(changes["agent_model_name"], "local-agent")
        self.assertEqual(changes["agent_model_instance"], "local-agent-1")
        self.assertEqual(changes["agent_assigned_at"], "2026-05-13T16:45:00Z")

    def test_task_update_can_move_boards(self):
        payload = TaskUpdate(board_id="board2", status="doing")

        async def run():
            updated = TASK | payload.model_dump(mode="json", exclude_none=True)
            with patch.object(tasks, "get", AsyncMock(return_value=TASK)):
                with patch.object(tasks.boards, "require_board", AsyncMock()) as require_board:
                    with patch.object(tasks.store, "update", AsyncMock(return_value=updated)) as update:
                        await tasks.update("task1", payload)
                        return require_board.await_args.args[0], update.call_args.args[1]

        required_board, changes = asyncio.run(run())

        self.assertEqual(required_board, "board2")
        self.assertEqual(changes["board_id"], "board2")
        self.assertEqual(changes["status"], "doing")

    def test_task_update_can_clear_agent_metadata(self):
        payload = TaskUpdate(
            agent_model_name=None,
            agent_model_instance=None,
            agent_assigned_at=None,
        )

        async def run():
            updated = TASK | {
                "agent_model_name": None,
                "agent_model_instance": None,
                "agent_assigned_at": None,
            }
            with patch.object(tasks, "get", AsyncMock(return_value=TASK)):
                with patch.object(tasks.store, "update", AsyncMock(return_value=updated)) as update:
                    await tasks.update("task1", payload)
                    return update.call_args.args[1]

        changes = asyncio.run(run())

        self.assertIsNone(changes["agent_model_name"])
        self.assertIsNone(changes["agent_model_instance"])
        self.assertIsNone(changes["agent_assigned_at"])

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
