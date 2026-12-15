from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import ai, analytics, auth, curriculum, execution, health, profile
from app.core.config import get_settings
from app.database.migrations import ensure_schema_migrations
from app.database.session import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    ensure_schema_migrations(engine)
    yield


settings = get_settings()

app = FastAPI(
    title="LogicBloom API",
    description="LogicBloom — Think. Code. Grow. Backend API for Python Learning, Coding Practice, Secure Sandbox, and AI Mentor.",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(auth.router, prefix="/api")
app.include_router(profile.router, prefix="/api")
app.include_router(curriculum.router, prefix="/api")
app.include_router(execution.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")
app.include_router(ai.router, prefix="/api")


@app.get("/")
def root():
    return {
        "name": "LogicBloom API",
        "tagline": "Think. Code. Grow.",
        "docs": "/docs",
        "health": "/api/health",
    }
