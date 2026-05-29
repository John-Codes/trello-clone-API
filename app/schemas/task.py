from datetime import datetime

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    board_id: str
    title: str = Field(min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=1000)
    status: str = Field(default="todo", max_length=40)
    priority: int = Field(default=0, ge=0, le=5)
    order: int = Field(default=0, ge=0)
    due_at: datetime | None = None
    agent_model_name: str | None = Field(default=None, max_length=120)
    agent_model_instance: str | None = Field(default=None, max_length=160)
    agent_assigned_at: datetime | None = None


class TaskUpdate(BaseModel):
    board_id: str | None = None
    title: str | None = Field(default=None, min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=1000)
    status: str | None = Field(default=None, max_length=40)
    priority: int | None = Field(default=None, ge=0, le=5)
    order: int | None = Field(default=None, ge=0)
    due_at: datetime | None = None
    agent_model_name: str | None = Field(default=None, max_length=120)
    agent_model_instance: str | None = Field(default=None, max_length=160)
    agent_assigned_at: datetime | None = None


class TodoCreate(BaseModel):
    title: str = Field(min_length=1, max_length=160)


class TodoUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=160)
    done: bool | None = None
