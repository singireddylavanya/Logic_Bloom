from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.session import get_db
from app.models.models import Problem, Topic
from app.schemas.schemas import HealthResponse
from app.services.sandbox_service import SandboxService

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse)
def health_check(db: Session = Depends(get_db)):
    settings = get_settings()
    db_ok = True
    topics_count = 0
    problems_count = 0
    try:
        db.execute(text("SELECT 1"))
        topics_count = db.query(Topic).count()
        problems_count = db.query(Problem).count()
    except Exception:
        db_ok = False

    sandbox_ok, sandbox_mode, sandbox_msg = SandboxService.get_status()
    return HealthResponse(
        status="ok" if db_ok else "degraded",
        app_name=settings.APP_NAME,
        database_connected=db_ok,
        topics_count=topics_count,
        problems_count=problems_count,
        ai_configured=settings.ai_configured,
        ai_provider=settings.active_provider_name,
        sandbox_configured=sandbox_ok,
        sandbox_mode=sandbox_mode,
        sandbox_message=sandbox_msg,
    )
