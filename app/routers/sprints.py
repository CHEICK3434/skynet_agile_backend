import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import date, timedelta
from app.database import get_db
from app.models.sprint import Sprint
from app.models.user_story import UserStory
from app.models.user import UserRole, User
from app.schemas.sprint import SprintCreate, SprintUpdate, SprintResponse
from app.deps import get_current_user, require_role

router = APIRouter()


@router.post("/{project_id}/sprints", response_model=SprintResponse, status_code=201)
async def create_sprint(
    project_id: uuid.UUID,
    data: SprintCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin, UserRole.chef_projet)),
):
    sprint = Sprint(**data.model_dump(), project_id=project_id)
    db.add(sprint)
    await db.commit()
    await db.refresh(sprint)
    return sprint


@router.get("/{project_id}/sprints", response_model=list[SprintResponse])
async def list_sprints(
    project_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Sprint).where(Sprint.project_id == project_id))
    return result.scalars().all()


@router.put("/{project_id}/sprints/{sprint_id}", response_model=SprintResponse)
async def update_sprint(
    project_id: uuid.UUID,
    sprint_id: uuid.UUID,
    data: SprintUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin, UserRole.chef_projet)),
):
    result = await db.execute(select(Sprint).where(Sprint.id == sprint_id, Sprint.project_id == project_id))
    sprint = result.scalar_one_or_none()
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint introuvable")

    for key, value in data.model_dump(exclude_none=True).items():
        setattr(sprint, key, value)

    await db.commit()
    await db.refresh(sprint)
    return sprint


# ========== SPRINT PLANNING (NOUVEAUX ENDPOINTS) ==========
@router.patch("/{project_id}/sprints/{sprint_id}/start", response_model=SprintResponse)
async def start_sprint(
    project_id: uuid.UUID,
    sprint_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin, UserRole.chef_projet)),
):
    result = await db.execute(select(Sprint).where(Sprint.id == sprint_id, Sprint.project_id == project_id))
    sprint = result.scalar_one_or_none()
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint introuvable")
    if sprint.status != "planned":
        raise HTTPException(status_code=400, detail="Seul un sprint planifié peut être démarré")
    sprint.status = "active"
    await db.commit()
    await db.refresh(sprint)
    return sprint


@router.patch("/{project_id}/sprints/{sprint_id}/complete", response_model=SprintResponse)
async def complete_sprint(
    project_id: uuid.UUID,
    sprint_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin, UserRole.chef_projet)),
):
    result = await db.execute(select(Sprint).where(Sprint.id == sprint_id, Sprint.project_id == project_id))
    sprint = result.scalar_one_or_none()
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint introuvable")
    if sprint.status != "active":
        raise HTTPException(status_code=400, detail="Seul un sprint actif peut être terminé")
    sprint.status = "completed"
    await db.commit()
    await db.refresh(sprint)
    return sprint


# ========== BURNDOWN CHART ==========
@router.get("/{project_id}/sprints/{sprint_id}/burndown")
async def get_burndown_data(
    project_id: uuid.UUID,
    sprint_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Sprint).where(Sprint.id == sprint_id, Sprint.project_id == project_id))
    sprint = result.scalar_one_or_none()
    if not sprint:
        raise HTTPException(status_code=404, detail="Sprint introuvable")

    stories_result = await db.execute(select(UserStory).where(UserStory.sprint_id == sprint_id))
    stories = stories_result.scalars().all()
    total_points = sum((s.story_points or 0) for s in stories)

    start = sprint.start_date
    end = sprint.end_date
    delta = (end - start).days
    if delta < 0:
        raise HTTPException(400, "Date de fin antérieure à la date de début")
    dates = [start + timedelta(days=i) for i in range(delta + 1)]

    remaining_per_day = []
    for i, d in enumerate(dates):
        ratio = 1 - (i / max(delta, 1))
        remaining = round(total_points * ratio, 1)
        remaining_per_day.append({
            "date": d.isoformat(),
            "remaining_points": remaining
        })
    return remaining_per_day