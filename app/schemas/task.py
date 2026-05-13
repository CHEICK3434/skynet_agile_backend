import uuid
from datetime import datetime
from pydantic import BaseModel
from app.models.task import TaskStatus


class TaskCreate(BaseModel):
    title: str
    description: str | None = None
    estimated_hours: float | None = None
    assigned_to: uuid.UUID | None = None


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: TaskStatus | None = None
    estimated_hours: float | None = None
    logged_hours: float | None = None
    assigned_to: uuid.UUID | None = None


class TaskResponse(BaseModel):
    id: uuid.UUID
    user_story_id: uuid.UUID
    title: str
    description: str | None
    status: TaskStatus
    estimated_hours: float | None
    logged_hours: float
    assigned_to: uuid.UUID | None
    created_at: datetime

    model_config = {"from_attributes": True}


# Ajout pour le log de temps
class TimeLog(BaseModel):
    hours: float