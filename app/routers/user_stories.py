import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user_story import UserStory
from app.models.user import UserRole, User
from app.schemas.user_story import UserStoryCreate, UserStoryUpdate, UserStoryResponse
from app.deps import get_current_user, require_role

router = APIRouter()


@router.post("/{project_id}/stories", response_model=UserStoryResponse, status_code=201)
async def create_story(
    project_id: uuid.UUID,
    data: UserStoryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin, UserRole.chef_projet)),
):
    story = UserStory(**data.model_dump(), project_id=project_id, created_by=current_user.id)
    db.add(story)
    await db.commit()
    await db.refresh(story)
    return story


@router.get("/{project_id}/stories", response_model=list[UserStoryResponse])
async def list_stories(
    project_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(UserStory).where(UserStory.project_id == project_id))
    return result.scalars().all()


@router.put("/{project_id}/stories/{story_id}", response_model=UserStoryResponse)
async def update_story(
    project_id: uuid.UUID,
    story_id: uuid.UUID,
    data: UserStoryUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(UserStory).where(UserStory.id == story_id))
    story = result.scalar_one_or_none()
    if not story:
        raise HTTPException(status_code=404, detail="User Story introuvable")

    for key, value in data.model_dump(exclude_none=True).items():
        setattr(story, key, value)

    await db.commit()
    await db.refresh(story)
    return story


@router.delete("/{project_id}/stories/{story_id}", status_code=204)
async def delete_story(
    project_id: uuid.UUID,
    story_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin, UserRole.chef_projet)),
):
    result = await db.execute(select(UserStory).where(UserStory.id == story_id))
    story = result.scalar_one_or_none()
    if not story:
        raise HTTPException(status_code=404, detail="User Story introuvable")
    await db.delete(story)
    await db.commit()