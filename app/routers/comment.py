from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.comment import Comment
from app.models.user import User
from app.models.user_story import UserStory
from app.models.task import Task
from app.models.notification import Notification
from app.schemas.comment import CommentCreate, CommentUpdate, CommentResponse
from app.deps import get_current_user
from uuid import UUID

router = APIRouter(prefix="/comments", tags=["Comments"])

@router.post("/", response_model=CommentResponse, status_code=201)
async def create_comment(
    data: CommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not data.story_id and not data.task_id:
        raise HTTPException(400, "Il faut fournir story_id ou task_id")
    
    comment = Comment(
        story_id=data.story_id,
        task_id=data.task_id,
        author_id=current_user.id,
        content=data.content,
    )
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    
    # Notifications
    if data.story_id:
        story = await db.execute(select(UserStory).where(UserStory.id == data.story_id))
        story = story.scalar_one_or_none()
        if story:
            notified_users = set()
            if story.assigned_to:
                notified_users.add(story.assigned_to)
            if story.created_by:
                notified_users.add(story.created_by)
            notified_users.discard(current_user.id)
            for uid in notified_users:
                notif = Notification(
                    user_id=uid,
                    title="Nouveau commentaire",
                    message=f"{current_user.username} a commenté la story '{story.title}'"
                )
                db.add(notif)
    elif data.task_id:
        task = await db.execute(select(Task).where(Task.id == data.task_id))
        task = task.scalar_one_or_none()
        if task:
            notified_users = set()
            if task.assigned_to:
                notified_users.add(task.assigned_to)
            notified_users.discard(current_user.id)
            for uid in notified_users:
                notif = Notification(
                    user_id=uid,
                    title="Nouveau commentaire",
                    message=f"{current_user.username} a commenté la tâche '{task.title}'"
                )
                db.add(notif)
    
    await db.commit()
    return comment

@router.get("/story/{story_id}", response_model=list[CommentResponse])
async def get_comments_for_story(
    story_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        story_id = UUID(story_id)
    except:
        raise HTTPException(400, "ID invalide")
    result = await db.execute(
        select(Comment).where(Comment.story_id == story_id).order_by(Comment.created_at.asc())
    )
    return result.scalars().all()

@router.get("/task/{task_id}", response_model=list[CommentResponse])
async def get_comments_for_task(
    task_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        task_id = UUID(task_id)
    except:
        raise HTTPException(400, "ID invalide")
    result = await db.execute(
        select(Comment).where(Comment.task_id == task_id).order_by(Comment.created_at.asc())
    )
    return result.scalars().all()