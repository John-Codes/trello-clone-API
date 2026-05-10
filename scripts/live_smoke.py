import asyncio

from app.schemas.board import BoardCreate
from app.schemas.project import ProjectCreate
from app.schemas.task import TaskCreate, TaskUpdate
from app.services import boards, projects, tasks


async def main() -> None:
    project = await projects.create(ProjectCreate(name="Smoke Test"))
    board = await boards.create(BoardCreate(project_id=project["id"], name="API"))
    task = await tasks.create(TaskCreate(board_id=board["id"], title="Verify flow"))
    task = await tasks.update(task["id"], TaskUpdate(status="done"))
    print({"project": project["id"], "board": board["id"], "task": task["id"]})


if __name__ == "__main__":
    asyncio.run(main())
