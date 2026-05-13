import uuid
from datetime import datetime
from pydantic import BaseModel


class CommentCreate(BaseModel):
    story_id: uuid.UUID | None = None
    task_id: uuid.UUID | None = None
    content: str

class CommentUpdate(BaseModel):
    content: str | None = None

class CommentResponse(BaseModel):
    id: uuid.UUID
    content: str
    author_id: uuid.UUID
    story_id: uuid.UUID | None
    task_id: uuid.UUID | None
    created_at: datetime
    model_config = {"from_attributes": True}