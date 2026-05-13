import uuid
from datetime import datetime
from pydantic import BaseModel
from app.models.user_story import StoryStatus, Priority


class UserStoryCreate(BaseModel):
    title: str
    description: str | None = None
    acceptance_criteria: str | None = None
    priority: Priority = Priority.medium
    story_points: int = 0
    assigned_to: uuid.UUID | None = None


class UserStoryUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    acceptance_criteria: str | None = None
    status: StoryStatus | None = None
    priority: Priority | None = None
    story_points: int | None = None
    sprint_id: uuid.UUID | None = None
    assigned_to: uuid.UUID | None = None


class UserStoryResponse(BaseModel):
    id: uuid.UUID
    project_id: uuid.UUID
    sprint_id: uuid.UUID | None
    title: str
    description: str | None
    acceptance_criteria: str | None
    status: StoryStatus
    priority: Priority
    story_points: int
    assigned_to: uuid.UUID | None
    created_by: uuid.UUID
    created_at: datetime

    model_config = {"from_attributes": True}