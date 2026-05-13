from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db
from app.routers import auth, projects, sprints, user_stories, tasks, admin, notifications, members
from app.routers.comment import router as comments_router

# 🔽 FORCER l'import du modèle ProjectMember pour que SQLAlchemy le détecte
from app.models import project_member


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="Agile Sky Net API",
    version="1.0.0",
    description="Plateforme de gestion de projets Agile pour Sky Net Télécom",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(projects.router, prefix="/api/v1/projects", tags=["Projects"])
app.include_router(sprints.router, prefix="/api/v1/projects", tags=["Sprints"])
app.include_router(user_stories.router, prefix="/api/v1/projects", tags=["User Stories"])
app.include_router(tasks.router, prefix="/api/v1/stories", tags=["Tasks"])
app.include_router(admin.router, prefix="/api/v1")
app.include_router(notifications.router, prefix="/api/v1")
app.include_router(comments_router, prefix="/api/v1")
app.include_router(members.router, prefix="/api/v1/projects", tags=["Members"])  # 🔽 Routeur membres


@app.get("/")
async def root():
    return {"message": "Agile Sky Net API v1.0.0", "docs": "/docs"}