import re
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.security import get_current_student
from app.database.session import get_db
from app.models.models import Student, Topic
from app.schemas.schemas import StudentProfileOut, StudentProfileUpdate
from app.services.progress_service import ProgressService

router = APIRouter(prefix="/profile", tags=["Profile"])
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _build_profile_response(db: Session, student) -> StudentProfileOut:
    overview = ProgressService.get_progress_overview(db, student)
    current_topic = overview.get("current_topic")
    return StudentProfileOut(
        id=student.id,
        name=student.name,
        username=student.username,
        email=student.email,
        bio=student.bio,
        goal_title=student.goal_title,
        goal_target_date=student.goal_target_date,
        daily_target_problems=student.daily_target_problems,
        preferred_editor_font_size=student.preferred_editor_font_size,
        preferred_difficulty=student.preferred_difficulty,
        current_topic_id=current_topic["id"] if current_topic else student.current_topic_id,
        current_topic_slug=current_topic["slug"] if current_topic else None,
        current_topic_title=current_topic["title"] if current_topic else None,
        stats={
            "overall_percentage": overview["overall_percentage"],
            "solved_questions": overview["solved_questions"],
            "total_questions": overview["total_questions"],
            "completed_topics": overview["completed_topics"],
            "total_topics": overview["total_topics"],
            "completed_lessons": overview["completed_lessons"],
            "total_lessons": overview["total_lessons"],
        },
    )


@router.get("", response_model=StudentProfileOut)
def get_profile(
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    return _build_profile_response(db, current_student)


@router.put("", response_model=StudentProfileOut)
def update_profile(
    payload: StudentProfileUpdate,
    current_student: Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    student = current_student
    update_data = payload.model_dump(exclude_unset=True)

    if "current_topic_id" in update_data and update_data["current_topic_id"] is not None:
        topic_exists = db.query(Topic).filter(Topic.id == update_data["current_topic_id"]).first()
        if not topic_exists:
            raise HTTPException(status_code=404, detail="Selected current topic does not exist.")

    if "email" in update_data:
        raw_email = update_data["email"]
        if raw_email is not None:
            clean_email = raw_email.strip().lower()
            if clean_email == "":
                update_data["email"] = None
            else:
                if not _EMAIL_RE.match(clean_email):
                    raise HTTPException(status_code=400, detail="Please enter a valid email address.")
                clash = (
                    db.query(Student)
                    .filter(func.lower(Student.email) == clean_email, Student.id != student.id)
                    .first()
                )
                if clash:
                    raise HTTPException(status_code=409, detail="This email address is already used by another account.")
                update_data["email"] = clean_email

    for field, value in update_data.items():
        setattr(student, field, value)

    student.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(student)
    return _build_profile_response(db, student)
