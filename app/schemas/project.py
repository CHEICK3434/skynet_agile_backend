import uuid
from datetime import datetime, date
from pydantic import BaseModel
from app.models.project import ProjectStatus


class ProjectCreate(BaseModel):
    name: str
    description: str | None = None
    start_date: date
    end_date: date | None = None
    client_id: uuid.UUID | None = None


class ProjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    status: ProjectStatus | None = None
    end_date: date | None = None
    velocity: int | None = None


class ProjectResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None
    status: ProjectStatus
    start_date: date
    end_date: date | None
    owner_id: uuid.UUID
    client_id: uuid.UUID | None
    velocity: int
    created_at: datetime

    model_config = {"from_attributes": True}