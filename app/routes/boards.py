from fastapi import APIRouter, Query, Response, status

from app.schemas.board import BoardCreate, BoardUpdate
from app.services import boards


router = APIRouter(prefix="/boards", tags=["boards"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_board(payload: BoardCreate):
    return await boards.create(payload)


@router.get("")
async def list_boards(
    project_id: str | None = None,
    limit: int = Query(50, ge=1, le=200),
    skip: int = 0,
):
    return await boards.list_all(project_id, limit, skip)


@router.get("/{board_id}")
async def get_board(board_id: str):
    return await boards.get(board_id)


@router.patch("/{board_id}")
async def update_board(board_id: str, payload: BoardUpdate):
    return await boards.update(board_id, payload)


@router.delete("/{board_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_board(board_id: str):
    await boards.delete(board_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
