import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.task import Task
from app.models.user_story import UserStory
from app.models.sprint import Sprint
from app.models.project import Project
from app.models.user import User
from app.models.project_member import ProjectMember
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse, TimeLog
from app.deps import get_current_user

router = APIRouter()


@router.post("/{story_id}/tasks", response_model=TaskResponse, status_code=201)
async def create_task(
    story_id: uuid.UUID,
    data: TaskCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = Task(**data.model_dump(), user_story_id=story_id)
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task


@router.get("/my-tasks", response_model=list[dict])
async def get_my_tasks(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retourne les tâches assignées à l'utilisateur, filtrées par les projets dont il est membre."""

    # 1. Récupérer les projets dont l'utilisateur est membre
    member_result = await db.execute(
        select(ProjectMember).where(ProjectMember.user_id == current_user.id)
    )
    memberships = member_result.scalars().all()
    member_project_ids = {m.project_id for m in memberships}

    # 2. Récupérer toutes les tâches assignées à l'utilisateur
    result = await db.execute(
        select(Task).where(Task.assigned_to == current_user.id)
    )
    tasks = result.scalars().all()

    enriched = []
    for task in tasks:
        # Récupérer la story
        story_result = await db.execute(
            select(UserStory).where(UserStory.id == task.user_story_id)
        )
        story = story_result.scalar_one_or_none()

        sprint = None
        project = None

        if story:
            if story.sprint_id:
                sprint_result = await db.execute(
                    select(Sprint).where(Sprint.id == story.sprint_id)
                )
                sprint = sprint_result.scalar_one_or_none()

            project_result = await db.execute(
                select(Project).where(Project.id == story.project_id)
            )
            project = project_result.scalar_one_or_none()

        # 3. Filtrer : garder uniquement les tâches des projets dont il est membre
        if project and project.id not in member_project_ids:
            continue

        enriched.append({
            "id": str(task.id),
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "estimated_hours": task.estimated_hours,
            "logged_hours": task.logged_hours,
            "assigned_to": str(task.assigned_to) if task.assigned_to else None,
            "created_at": task.created_at.isoformat(),
            "user_story_id": str(task.user_story_id),
            "story_title": story.title if story else "Story inconnue",
            "sprint_name": f"Sprint {sprint.number}" if sprint else "Non assigné",
            "project_name": project.name if project else "Projet inconnu",
            "project_id": str(project.id) if project else None,
        })

    return enriched


@router.get("/{story_id}/tasks", response_model=list[TaskResponse])
async def list_tasks(
    story_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Task).where(Task.user_story_id == story_id))
    return result.scalars().all()


@router.put("/{story_id}/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    story_id: uuid.UUID,
    task_id: uuid.UUID,
    data: TaskUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Tâche introuvable")

    for key, value in data.model_dump(exclude_none=True).items():
        setattr(task, key, value)

    await db.commit()
    await db.refresh(task)
    return task


@router.delete("/{story_id}/tasks/{task_id}", status_code=204)
async def delete_task(
    story_id: uuid.UUID,
    task_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Tâche introuvable")
    await db.delete(task)
    await db.commit()


@router.patch("/{story_id}/tasks/{task_id}/log-time", response_model=TaskResponse)
async def log_time(
    story_id: uuid.UUID,
    task_id: uuid.UUID,
    data: TimeLog,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Task).where(Task.id == task_id, Task.user_story_id == story_id)
    )
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Tâche introuvable")
    task.logged_hours = (task.logged_hours or 0) + data.hours
    await db.commit()
    await db.refresh(task)
    return task