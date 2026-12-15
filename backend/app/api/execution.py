from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import get_current_student
from app.database.session import get_db
from app.models.models import LearningActivity, Problem, Student, Submission, TestCase
from app.schemas.schemas import (
    EvaluationResultOut,
    ExecuteCustomIn,
    ExecutionResultOut,
    RunTestsIn,
    SubmitCodeIn,
)
from app.services.progress_service import ProgressService
from app.services.sandbox_service import SandboxService

router = APIRouter(tags=["Execution"])


@router.get("/sandbox/status")
def sandbox_status():
    configured, mode, msg = SandboxService.get_status()
    return {
        "sandbox_configured": configured,
        "sandbox_mode": mode,
        "message": msg,
    }


@router.post("/execute", response_model=ExecutionResultOut)
def execute_with_custom_input(
    payload: ExecuteCustomIn,
    current_student: Student = Depends(get_current_student),
):
    result = SandboxService.execute_python(payload.code, payload.custom_input)
    if not result["sandbox_configured"]:
        raise HTTPException(
            status_code=503,
            detail={
                "sandbox_configured": False,
                "sandbox_mode": result["sandbox_mode"],
                "status": "Sandbox Not Configured",
                "message": result["message"],
            },
        )
    return ExecutionResultOut(**result)


@router.post("/run-tests", response_model=EvaluationResultOut)
def run_public_tests(
    payload: RunTestsIn,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    problem = db.query(Problem).filter(Problem.id == payload.problem_id).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found.")

    public_cases = (
        db.query(TestCase)
        .filter(TestCase.problem_id == problem.id, TestCase.is_hidden == False)
        .order_by(TestCase.order_index.asc())
        .all()
    )
    evaluation = SandboxService.evaluate_cases(payload.code, public_cases, include_hidden_details=False)
    if not evaluation["sandbox_configured"]:
        raise HTTPException(
            status_code=503,
            detail={
                "sandbox_configured": False,
                "sandbox_mode": evaluation["sandbox_mode"],
                "verdict": "Sandbox Not Configured",
                "message": evaluation["message"],
            },
        )
    return EvaluationResultOut(**evaluation)


@router.post("/submit", response_model=EvaluationResultOut)
def submit_program(
    payload: SubmitCodeIn,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    student = current_student
    problem = db.query(Problem).filter(Problem.id == payload.problem_id).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found.")

    all_cases = (
        db.query(TestCase)
        .filter(TestCase.problem_id == problem.id)
        .order_by(TestCase.order_index.asc())
        .all()
    )
    evaluation = SandboxService.evaluate_cases(payload.code, all_cases, include_hidden_details=False)
    if not evaluation["sandbox_configured"]:
        raise HTTPException(
            status_code=503,
            detail={
                "sandbox_configured": False,
                "sandbox_mode": evaluation["sandbox_mode"],
                "verdict": "Sandbox Not Configured",
                "message": evaluation["message"],
            },
        )

    submission = Submission(
        student_id=student.id,
        problem_id=problem.id,
        code=payload.code,
        verdict=evaluation["verdict"],
        passed_cases=evaluation["passed_cases"],
        total_cases=evaluation["total_cases"],
        execution_time_ms=evaluation["execution_time_ms"],
        output_summary=f"{evaluation['passed_cases']}/{evaluation['total_cases']} test cases passed",
    )
    db.add(submission)

    student.current_topic_id = problem.topic_id
    db.add(
        LearningActivity(
            student_id=student.id,
            activity_date=date.today(),
            activity_type="problem_solved" if evaluation["verdict"] == "Accepted" else "submission",
            title=f"{'Solved' if evaluation['verdict'] == 'Accepted' else 'Attempted'}: {problem.title}",
            topic_id=problem.topic_id,
            problem_id=problem.id,
            status=evaluation["verdict"],
        )
    )
    db.commit()
    db.refresh(submission)
    ProgressService.recompute_topic_progress(db, student.id, problem.topic_id)

    evaluation["submission_id"] = submission.id
    return EvaluationResultOut(**evaluation)
