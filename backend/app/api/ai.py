from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import get_current_student
from app.database.session import get_db
from app.models.models import Problem, Student
from app.schemas.schemas import AIHistoryOut, AIMentorResponseOut, AIRequestIn, AIStatusOut
from app.services.ai_mentor_service import AIMentorService, AIMentorError
from app.services.ai_providers import AIProviderManager

router = APIRouter(prefix="/ai", tags=["AI Mentor"])


@router.get("/status", response_model=AIStatusOut)
async def ai_status():
    settings = get_settings()
    return await AIProviderManager.get_status(settings, check_ollama=True)


@router.get("/history/{problem_id}", response_model=AIHistoryOut)
def get_ai_history(
    problem_id: int,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    student = current_student
    problem = db.query(Problem).filter(Problem.id == problem_id).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found.")

    history = AIMentorService.get_or_create_history(db, student.id, problem.id)
    return AIHistoryOut(
        ai_configured=settings.ai_configured,
        ai_provider=settings.active_provider_name,
        ai_model=settings.active_model_name,
        problem_id=problem.id,
        hints_used=history.hints_used,
        solution_unlocked=history.solution_unlocked,
        hint_1=history.hint_1,
        hint_2=history.hint_2,
        hint_3=history.hint_3,
        solution_data=history.solution_data if history.solution_unlocked else None,
        chat_messages=history.chat_messages or [],
    )


@router.post("/reset/{problem_id}", response_model=AIHistoryOut)
def reset_ai_history(
    problem_id: int,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    student = current_student
    problem = db.query(Problem).filter(Problem.id == problem_id).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found.")

    history = AIMentorService.get_or_create_history(db, student.id, problem.id)
    history.hints_used = 0
    history.hint_1 = None
    history.hint_2 = None
    history.hint_3 = None
    history.solution_unlocked = False
    history.solution_data = None
    history.chat_messages = []
    db.commit()
    db.refresh(history)

    return AIHistoryOut(
        ai_configured=settings.ai_configured,
        ai_provider=settings.active_provider_name,
        ai_model=settings.active_model_name,
        problem_id=problem.id,
        hints_used=0,
        solution_unlocked=False,
        chat_messages=[],
    )


async def _handle_mentor_action(
    action: str,
    payload: AIRequestIn,
    student: Student,
    db: Session,
) -> AIMentorResponseOut:
    problem = db.query(Problem).filter(Problem.id == payload.problem_id).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found.")

    try:
        res = await AIMentorService.run_action(
            db=db,
            student=student,
            problem=problem,
            action=action,
            code=payload.code,
            error_output=payload.error_output or "",
            failed_cases_summary=payload.failed_cases_summary or "",
            question=payload.question or "",
        )
    except AIMentorError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"AI Mentor provider error: {exc}")

    return AIMentorResponseOut(**res)


@router.post("/understand", response_model=AIMentorResponseOut)
async def ai_understand(
    payload: AIRequestIn,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return await _handle_mentor_action("understand", payload, current_student, db)


@router.post("/theory", response_model=AIMentorResponseOut)
async def ai_theory(
    payload: AIRequestIn,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return await _handle_mentor_action("theory", payload, current_student, db)


@router.post("/hint", response_model=AIMentorResponseOut)
async def ai_hint(
    payload: AIRequestIn,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return await _handle_mentor_action("hint", payload, current_student, db)


@router.post("/build-logic", response_model=AIMentorResponseOut)
async def ai_build_logic(
    payload: AIRequestIn,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return await _handle_mentor_action("build-logic", payload, current_student, db)


@router.post("/explain-code", response_model=AIMentorResponseOut)
async def ai_explain_code(
    payload: AIRequestIn,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return await _handle_mentor_action("explain-code", payload, current_student, db)


@router.post("/debug", response_model=AIMentorResponseOut)
async def ai_debug(
    payload: AIRequestIn,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return await _handle_mentor_action("debug", payload, current_student, db)


@router.post("/analyze-failures", response_model=AIMentorResponseOut)
async def ai_analyze_failures(
    payload: AIRequestIn,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return await _handle_mentor_action("analyze-failures", payload, current_student, db)


@router.post("/solution", response_model=AIMentorResponseOut)
async def ai_solution(
    payload: AIRequestIn,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    res = await _handle_mentor_action("solution", payload, current_student, db)
    if res.ai_configured and not res.solution_unlocked:
        raise HTTPException(status_code=403, detail=res.message)
    return res


@router.post("/chat", response_model=AIMentorResponseOut)
async def ai_chat(
    payload: AIRequestIn,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return await _handle_mentor_action("chat", payload, current_student, db)
