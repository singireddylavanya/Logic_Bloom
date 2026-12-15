from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.security import get_current_student
from app.database.session import get_db
from app.models.models import Problem, Student, Submission, Topic
from app.schemas.schemas import SubmissionOut
from app.services.progress_service import ProgressService

router = APIRouter(tags=["Analytics"])


@router.get("/submissions", response_model=List[SubmissionOut])
def list_submissions(
    topic_id: Optional[int] = Query(default=None),
    verdict: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    student = current_student
    query = db.query(Submission).filter(Submission.student_id == student.id)
    if verdict and verdict != "All":
        query = query.filter(Submission.verdict == verdict)
    subs = query.order_by(Submission.created_at.desc()).limit(limit).all()

    prob_map = {p.id: p for p in db.query(Problem).all()}
    topic_map = {t.id: t for t in db.query(Topic).all()}

    results = []
    for s in subs:
        p = prob_map.get(s.problem_id)
        if not p:
            continue
        if topic_id is not None and p.topic_id != topic_id:
            continue
        t = topic_map.get(p.topic_id)
        results.append(
            SubmissionOut(
                id=s.id,
                problem_id=s.problem_id,
                question_code=p.question_code,
                problem_title=p.title,
                topic_id=p.topic_id,
                topic_title=t.title if t else "",
                difficulty=p.difficulty,
                verdict=s.verdict,
                passed_cases=s.passed_cases,
                total_cases=s.total_cases,
                execution_time_ms=s.execution_time_ms,
                output_summary=s.output_summary,
                created_at=s.created_at,
            )
        )
    return results


@router.get("/progress")
def get_progress(
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return ProgressService.get_progress_overview(db, current_student)


@router.get("/results")
def get_results(
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return ProgressService.get_results_analytics(db, current_student)
