import re
import secrets
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.security import (
    create_user_session,
    get_current_student,
    hash_password,
    hash_token,
    verify_password,
)
from app.database.session import get_db
from app.models.models import Student, Topic, TopicProgress, UserSession
from app.schemas.schemas import (
    AuthSessionOut,
    AuthUserOut,
    ForgotPasswordIn,
    LoginIn,
    ResetPasswordIn,
    SignUpIn,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])
_bearer = HTTPBearer(auto_error=False)
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _build_unique_username(db: Session, email: str, full_name: str) -> str:
    base = re.sub(r"[^a-z0-9_]", "", (email.split("@")[0] or full_name).lower())[:24] or "learner"
    candidate = base
    suffix = 1
    while db.query(Student).filter(func.lower(Student.username) == candidate.lower()).first():
        suffix += 1
        candidate = f"{base[:20]}_{suffix}"
    return candidate


def _to_auth_user(student: Student) -> AuthUserOut:
    return AuthUserOut(
        id=student.id,
        name=student.name,
        username=student.username,
        email=student.email,
        current_topic_id=student.current_topic_id,
    )


@router.post("/signup", response_model=AuthSessionOut, status_code=status.HTTP_201_CREATED)
def signup(payload: SignUpIn, db: Session = Depends(get_db)):
    full_name = payload.full_name.strip()
    email = payload.email.strip().lower()

    if len(full_name) < 2:
        raise HTTPException(status_code=400, detail="Full name must be at least 2 characters.")
    if not _EMAIL_RE.match(email):
        raise HTTPException(status_code=400, detail="Please enter a valid email address.")
    if payload.password != payload.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match.")
    if len(payload.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters.")

    existing = db.query(Student).filter(func.lower(Student.email) == email).first()
    if existing:
        raise HTTPException(status_code=409, detail="An account with this email address already exists.")

    topics = db.query(Topic).order_by(Topic.order_index.asc()).all()
    first_topic = topics[0] if topics else None
    username = _build_unique_username(db, email, full_name)

    student = Student(
        name=full_name,
        username=username,
        email=email,
        password_hash=hash_password(payload.password),
        is_active=True,
        bio="Building strong Python & logic foundations.",
        goal_title=f"Complete {first_topic.title}" if first_topic else "Complete Python Fundamentals",
        goal_target_date="2026-12-30",
        daily_target_problems=3,
        preferred_editor_font_size=14,
        preferred_difficulty="Basic",
        current_topic_id=first_topic.id if first_topic else None,
    )
    db.add(student)
    db.flush()

    for topic in topics:
        db.add(
            TopicProgress(
                student_id=student.id,
                topic_id=topic.id,
                solved_count=0,
                attempted_count=0,
                completed_lessons=0,
                is_completed=False,
            )
        )
    db.commit()
    db.refresh(student)

    token = create_user_session(db, student.id, remember_me=False)
    return AuthSessionOut(token=token, remember_me=False, user=_to_auth_user(student))


@router.post("/login", response_model=AuthSessionOut)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    ident = payload.identifier.strip().lower()
    student = (
        db.query(Student)
        .filter((func.lower(Student.email) == ident) | (func.lower(Student.username) == ident))
        .first()
    )
    if not student:
        raise HTTPException(status_code=401, detail="Invalid email/username or password.")

    if not student.password_hash:
        raise HTTPException(
            status_code=403,
            detail="This legacy profile does not have a password set yet. Use 'Forgot Password?' to set a password.",
        )

    if not verify_password(payload.password, student.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email/username or password.")

    if not student.is_active:
        raise HTTPException(status_code=403, detail="This account is currently disabled.")

    token = create_user_session(db, student.id, remember_me=payload.remember_me)
    return AuthSessionOut(token=token, remember_me=payload.remember_me, user=_to_auth_user(student))


@router.get("/me", response_model=AuthUserOut)
def get_me(current_student: Student = Depends(get_current_student)):
    return _to_auth_user(current_student)


@router.post("/logout")
def logout(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
    db: Session = Depends(get_db),
):
    if credentials and credentials.credentials:
        digest = hash_token(credentials.credentials)
        db.query(UserSession).filter(UserSession.token_hash == digest).delete()
        db.commit()
    return {"status": "logged_out"}


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordIn, db: Session = Depends(get_db)):
    ident = payload.identifier.strip().lower()
    student = (
        db.query(Student)
        .filter((func.lower(Student.email) == ident) | (func.lower(Student.username) == ident))
        .first()
    )
    if not student:
        # Avoid leaking whether an account exists, while staying helpful for local dev
        return {
            "status": "ok",
            "message": "If an account matches that identifier, a password reset code has been generated.",
        }

    code = secrets.token_hex(4).upper()
    student.reset_token = code
    student.reset_expires_at = datetime.utcnow() + timedelta(minutes=15)
    db.commit()
    return {
        "status": "ok",
        "message": "Local password reset code generated (valid for 15 minutes). No external email server is configured.",
        "local_reset_code": code,
    }


@router.post("/reset-password")
def reset_password(payload: ResetPasswordIn, db: Session = Depends(get_db)):
    if payload.new_password != payload.confirm_password:
        raise HTTPException(status_code=400, detail="Passwords do not match.")
    if len(payload.new_password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters.")

    ident = payload.identifier.strip().lower()
    student = (
        db.query(Student)
        .filter((func.lower(Student.email) == ident) | (func.lower(Student.username) == ident))
        .first()
    )
    if (
        not student
        or not student.reset_token
        or not student.reset_expires_at
        or student.reset_expires_at < datetime.utcnow()
        or student.reset_token != payload.reset_token.strip().upper()
    ):
        raise HTTPException(status_code=400, detail="Invalid or expired reset code.")

    student.password_hash = hash_password(payload.new_password)
    student.reset_token = None
    student.reset_expires_at = None
    # Revoke prior sessions on password reset
    db.query(UserSession).filter(UserSession.student_id == student.id).delete()
    db.commit()
    return {"status": "password_reset", "message": "Password updated. You can now log in."}
