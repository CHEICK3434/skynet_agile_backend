import uuid
from datetime import datetime, date
from pydantic import BaseModel
from app.models.sprint import SprintStatus


class SprintCreate(BaseModel):
    number: int
    goal: str | None = None
    start_date: date
    end_date: date
    capacity: int = 0


class SprintUpdate(BaseModel):
    goal: str | None = None
    status: SprintStatus | None = None
    capacity: int | None = None
    velocity: int | None = None


class SprintResponse(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    number: int
    goal: str | None
    status: SprintStatus
    start_date: date
    end_date: date
    capacity: int
    velocity: int
    created_at: datetime

    model_config = {"from_attributes": True}