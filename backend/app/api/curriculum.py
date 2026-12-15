from datetime import date, datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.security import get_current_student
from app.database.session import get_db
from app.models.models import (
    LearningActivity,
    LessonProgress,
    Problem,
    Student,
    Submission,
    TestCase,
    TheoryLesson,
    Topic,
)
from app.schemas.schemas import (
    LessonCompleteIn,
    ProblemDetailOut,
    ProblemSummaryOut,
    PublicTestCaseOut,
    TheoryLessonOut,
    TopicSummaryOut,
)
from app.services.progress_service import ProgressService

router = APIRouter(tags=["Curriculum"])


def _resolve_topic(db: Session, topic_ref: str) -> Topic:
    topic = None
    if topic_ref.isdigit():
        topic = db.query(Topic).filter(Topic.id == int(topic_ref)).first()
    if not topic:
        topic = db.query(Topic).filter(Topic.slug == topic_ref).first()
    if not topic:
        raise HTTPException(status_code=404, detail=f"Topic '{topic_ref}' not found.")
    return topic


def _resolve_problem(db: Session, problem_ref: str) -> Problem:
    problem = None
    if problem_ref.isdigit():
        problem = db.query(Problem).filter(Problem.id == int(problem_ref)).first()
    if not problem:
        problem = (
            db.query(Problem)
            .filter((Problem.slug == problem_ref) | (Problem.question_code == problem_ref))
            .first()
        )
    if not problem:
        raise HTTPException(status_code=404, detail=f"Problem '{problem_ref}' not found.")
    return problem


@router.get("/topics", response_model=List[TopicSummaryOut])
def list_topics(
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return ProgressService.get_topic_summaries(db, current_student)


@router.get("/topics/{topic_id}", response_model=TopicSummaryOut)
def get_topic(
    topic_id: str,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    topic = _resolve_topic(db, topic_id)
    summaries = ProgressService.get_topic_summaries(db, current_student)
    for item in summaries:
        if item["id"] == topic.id:
            return item
    raise HTTPException(status_code=404, detail="Topic summary not found.")


@router.get("/topics/{topic_id}/lessons", response_model=List[TheoryLessonOut])
def get_topic_lessons(
    topic_id: str,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    student = current_student
    topic = _resolve_topic(db, topic_id)
    lessons = (
        db.query(TheoryLesson)
        .filter(TheoryLesson.topic_id == topic.id)
        .order_by(TheoryLesson.order_index.asc())
        .all()
    )
    lp_map = {
        lp.lesson_id: lp
        for lp in db.query(LessonProgress)
        .filter(LessonProgress.student_id == student.id)
        .all()
    }
    return [
        TheoryLessonOut(
            id=l.id,
            topic_id=l.topic_id,
            order_index=l.order_index,
            title=l.title,
            subtitle=l.subtitle,
            level=l.level,
            introduction=l.introduction,
            definition=l.definition,
            why_used=l.why_used or [],
            where_used=l.where_used or [],
            how_it_works=l.how_it_works or "",
            subtopics=l.subtopics or [],
            types_classifications=l.types_classifications or [],
            syntax=l.syntax,
            line_by_line=l.line_by_line or [],
            examples=l.examples or [],
            intermediate_examples=l.intermediate_examples or [],
            advanced_examples=l.advanced_examples or [],
            step_by_step=l.step_by_step or [],
            dry_run=l.dry_run or [],
            expected_output=l.expected_output,
            common_mistakes=l.common_mistakes or [],
            syntax_runtime_errors=l.syntax_runtime_errors or [],
            comparisons=l.comparisons or [],
            real_world_apps=l.real_world_apps or [],
            interview_questions=l.interview_questions or [],
            knowledge_check=l.knowledge_check or [],
            is_completed=bool(lp_map.get(l.id) and lp_map[l.id].is_completed),
            quiz_score=lp_map[l.id].quiz_score if lp_map.get(l.id) else None,
        )
        for l in lessons
    ]


@router.post("/lessons/{lesson_id}/complete")
def complete_lesson(
    lesson_id: int,
    payload: LessonCompleteIn,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    student = current_student
    lesson = db.query(TheoryLesson).filter(TheoryLesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found.")

    lp = (
        db.query(LessonProgress)
        .filter(LessonProgress.student_id == student.id, LessonProgress.lesson_id == lesson.id)
        .first()
    )
    already_completed = bool(lp and lp.is_completed)
    if not lp:
        lp = LessonProgress(student_id=student.id, lesson_id=lesson.id)
        db.add(lp)

    lp.is_completed = True
    if payload.quiz_score is not None:
        lp.quiz_score = payload.quiz_score
    lp.completed_at = datetime.utcnow()

    # Set current topic to this lesson's topic
    student.current_topic_id = lesson.topic_id

    if not already_completed:
        db.add(
            LearningActivity(
                student_id=student.id,
                activity_date=date.today(),
                activity_type="lesson_completed",
                title=f"Completed Theory: {lesson.title}",
                topic_id=lesson.topic_id,
                status="Completed",
            )
        )

    db.commit()
    ProgressService.recompute_topic_progress(db, student.id, lesson.topic_id)
    return {"status": "completed", "lesson_id": lesson.id, "quiz_score": lp.quiz_score}


@router.get("/topics/{topic_id}/problems", response_model=List[ProblemSummaryOut])
def get_topic_problems(
    topic_id: str,
    difficulty: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    student = current_student
    topic = _resolve_topic(db, topic_id)

    query = db.query(Problem).filter(Problem.topic_id == topic.id)
    if difficulty and difficulty != "All":
        if difficulty not in ("Basic", "Intermediate", "Advanced"):
            raise HTTPException(status_code=400, detail="Invalid difficulty filter.")
        query = query.filter(Problem.difficulty == difficulty)
    if search and search.strip():
        pattern = f"%{search.strip()}%"
        query = query.filter(Problem.title.ilike(pattern) | Problem.question_code.ilike(pattern))

    problems = query.order_by(Problem.order_in_topic.asc(), Problem.id.asc()).all()
    problem_ids = [p.id for p in problems]

    subs = []
    if problem_ids:
        subs = (
            db.query(Submission)
            .filter(Submission.student_id == student.id, Submission.problem_id.in_(problem_ids))
            .order_by(Submission.created_at.desc())
            .all()
        )
    solved_set = {s.problem_id for s in subs if s.verdict == "Accepted"}
    attempted_set = {s.problem_id for s in subs}
    last_verdict_map = {}
    for s in subs:
        if s.problem_id not in last_verdict_map:
            last_verdict_map[s.problem_id] = s.verdict

    return [
        ProblemSummaryOut(
            id=p.id,
            question_code=p.question_code,
            slug=p.slug,
            topic_id=topic.id,
            topic_slug=topic.slug,
            topic_title=topic.title,
            order_in_topic=p.order_in_topic,
            title=p.title,
            difficulty=p.difficulty,
            related_concepts=p.related_concepts or [],
            solved=p.id in solved_set,
            attempted=p.id in attempted_set,
            last_verdict=last_verdict_map.get(p.id),
        )
        for p in problems
    ]


@router.get("/problems/{problem_id}", response_model=ProblemDetailOut)
def get_problem_detail(
    problem_id: str,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    student = current_student
    problem = _resolve_problem(db, problem_id)
    topic = db.query(Topic).filter(Topic.id == problem.topic_id).first()

    # Siblings within the same topic strictly (prev/next never cross unrelated topics!)
    topic_problem_ids = [
        pid
        for (pid,) in db.query(Problem.id)
        .filter(Problem.topic_id == problem.topic_id)
        .order_by(Problem.order_in_topic.asc(), Problem.id.asc())
        .all()
    ]
    idx = topic_problem_ids.index(problem.id) if problem.id in topic_problem_ids else 0
    prev_id = topic_problem_ids[idx - 1] if idx > 0 else None
    next_id = topic_problem_ids[idx + 1] if idx + 1 < len(topic_problem_ids) else None

    # Public test cases ONLY (never expose hidden test cases here!)
    public_cases = (
        db.query(TestCase)
        .filter(TestCase.problem_id == problem.id, TestCase.is_hidden == False)
        .order_by(TestCase.order_index.asc())
        .all()
    )
    hidden_count = (
        db.query(TestCase)
        .filter(TestCase.problem_id == problem.id, TestCase.is_hidden == True)
        .count()
    )

    solved = (
        db.query(Submission)
        .filter(
            Submission.student_id == student.id,
            Submission.problem_id == problem.id,
            Submission.verdict == "Accepted",
        )
        .first()
        is not None
    )

    return ProblemDetailOut(
        id=problem.id,
        question_code=problem.question_code,
        slug=problem.slug,
        topic_id=problem.topic_id,
        topic_slug=topic.slug if topic else "",
        topic_title=topic.title if topic else "",
        order_in_topic=problem.order_in_topic,
        total_in_topic=len(topic_problem_ids),
        prev_problem_id=prev_id,
        next_problem_id=next_id,
        title=problem.title,
        difficulty=problem.difficulty,
        description=problem.description,
        input_format=problem.input_format,
        output_format=problem.output_format,
        constraints=problem.constraints,
        sample_input=problem.sample_input,
        sample_output=problem.sample_output,
        sample_explanation=problem.sample_explanation,
        starter_code=problem.starter_code,
        related_concepts=problem.related_concepts or [],
        public_test_cases=[
            PublicTestCaseOut(
                id=tc.id,
                order_index=tc.order_index,
                input_data=tc.input_data,
                expected_output=tc.expected_output,
                explanation=tc.explanation,
            )
            for tc in public_cases
        ],
        hidden_test_count=hidden_count,
        solved=solved,
    )
