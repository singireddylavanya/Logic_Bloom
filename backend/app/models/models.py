from datetime import datetime, date
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from app.database.session import Base


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    username = Column(String(80), unique=True, nullable=True, index=True)
    email = Column(String(200), unique=True, nullable=True, index=True)
    password_hash = Column(String(256), nullable=True)
    reset_token = Column(String(120), nullable=True)
    reset_expires_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    bio = Column(String(300), nullable=True, default="Building strong Python & logic foundations.")
    goal_title = Column(String(200), nullable=False, default="Complete Python Fundamentals")
    goal_target_date = Column(String(30), nullable=False, default="2026-12-30")
    daily_target_problems = Column(Integer, nullable=False, default=3)
    preferred_editor_font_size = Column(Integer, nullable=False, default=14)
    preferred_difficulty = Column(String(20), nullable=False, default="Basic")
    current_topic_id = Column(Integer, ForeignKey("topics.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    sessions = relationship("UserSession", back_populates="student", cascade="all, delete-orphan")
    submissions = relationship("Submission", back_populates="student", cascade="all, delete-orphan")
    topic_progress = relationship("TopicProgress", back_populates="student", cascade="all, delete-orphan")
    lesson_progress = relationship("LessonProgress", back_populates="student", cascade="all, delete-orphan")
    hint_histories = relationship("HintHistory", back_populates="student", cascade="all, delete-orphan")
    activities = relationship("LearningActivity", back_populates="student", cascade="all, delete-orphan")


class UserSession(Base):
    __tablename__ = "user_sessions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    token_hash = Column(String(128), unique=True, nullable=False, index=True)
    remember_me = Column(Boolean, nullable=False, default=False)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    student = relationship("Student", back_populates="sessions")


class Topic(Base):
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    title = Column(String(120), unique=True, nullable=False)
    short_title = Column(String(60), nullable=False)
    order_index = Column(Integer, unique=True, nullable=False)
    level = Column(String(30), nullable=False)
    description = Column(Text, nullable=False)
    icon_name = Column(String(50), nullable=False, default="code")
    estimated_hours = Column(Integer, nullable=False, default=4)

    lessons = relationship("TheoryLesson", back_populates="topic", cascade="all, delete-orphan")
    problems = relationship("Problem", back_populates="topic", cascade="all, delete-orphan")
    topic_progress = relationship("TopicProgress", back_populates="topic", cascade="all, delete-orphan")


class TheoryLesson(Base):
    __tablename__ = "theory_lessons"

    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=False, index=True)
    order_index = Column(Integer, nullable=False, default=1)
    title = Column(String(150), nullable=False)
    subtitle = Column(String(250), nullable=False)
    level = Column(String(30), nullable=False)
    introduction = Column(Text, nullable=False)
    definition = Column(Text, nullable=False)
    why_used = Column(JSON, nullable=False, default=list)
    where_used = Column(JSON, nullable=False, default=list)
    how_it_works = Column(Text, nullable=False, default="")
    subtopics = Column(JSON, nullable=False, default=list)
    types_classifications = Column(JSON, nullable=False, default=list)
    syntax = Column(Text, nullable=False)
    line_by_line = Column(JSON, nullable=False, default=list)
    examples = Column(JSON, nullable=False, default=list)
    intermediate_examples = Column(JSON, nullable=False, default=list)
    advanced_examples = Column(JSON, nullable=False, default=list)
    step_by_step = Column(JSON, nullable=False, default=list)
    dry_run = Column(JSON, nullable=False, default=list)
    expected_output = Column(Text, nullable=False)
    common_mistakes = Column(JSON, nullable=False, default=list)
    syntax_runtime_errors = Column(JSON, nullable=False, default=list)
    comparisons = Column(JSON, nullable=False, default=list)
    real_world_apps = Column(JSON, nullable=False, default=list)
    interview_questions = Column(JSON, nullable=False, default=list)
    knowledge_check = Column(JSON, nullable=False, default=list)

    topic = relationship("Topic", back_populates="lessons")
    progress_records = relationship("LessonProgress", back_populates="lesson", cascade="all, delete-orphan")


class Problem(Base):
    __tablename__ = "problems"
    __table_args__ = (
        CheckConstraint("difficulty IN ('Basic', 'Intermediate', 'Advanced')", name="ck_problem_difficulty"),
    )

    id = Column(Integer, primary_key=True, index=True)
    question_code = Column(String(30), unique=True, nullable=False, index=True)
    slug = Column(String(150), unique=True, nullable=False, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=False, index=True)
    order_in_topic = Column(Integer, nullable=False, default=1)
    title = Column(String(200), unique=True, nullable=False)
    difficulty = Column(String(20), nullable=False, index=True)
    description = Column(Text, nullable=False)
    input_format = Column(Text, nullable=False)
    output_format = Column(Text, nullable=False)
    constraints = Column(Text, nullable=False)
    sample_input = Column(Text, nullable=False)
    sample_output = Column(Text, nullable=False)
    sample_explanation = Column(Text, nullable=False)
    starter_code = Column(Text, nullable=False)
    related_concepts = Column(JSON, nullable=False, default=list)

    topic = relationship("Topic", back_populates="problems")
    test_cases = relationship("TestCase", back_populates="problem", cascade="all, delete-orphan", order_by="TestCase.order_index")
    submissions = relationship("Submission", back_populates="problem", cascade="all, delete-orphan")
    hint_histories = relationship("HintHistory", back_populates="problem", cascade="all, delete-orphan")


class TestCase(Base):
    __tablename__ = "test_cases"

    id = Column(Integer, primary_key=True, index=True)
    problem_id = Column(Integer, ForeignKey("problems.id"), nullable=False, index=True)
    order_index = Column(Integer, nullable=False, default=1)
    input_data = Column(Text, nullable=False)
    expected_output = Column(Text, nullable=False)
    is_hidden = Column(Boolean, nullable=False, default=False, index=True)
    explanation = Column(Text, nullable=True)

    problem = relationship("Problem", back_populates="test_cases")


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    problem_id = Column(Integer, ForeignKey("problems.id"), nullable=False, index=True)
    code = Column(Text, nullable=False)
    verdict = Column(String(50), nullable=False, index=True)
    passed_cases = Column(Integer, nullable=False, default=0)
    total_cases = Column(Integer, nullable=False, default=0)
    execution_time_ms = Column(Float, nullable=False, default=0.0)
    output_summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    student = relationship("Student", back_populates="submissions")
    problem = relationship("Problem", back_populates="submissions")


class TopicProgress(Base):
    __tablename__ = "topic_progress"
    __table_args__ = (UniqueConstraint("student_id", "topic_id", name="uq_student_topic"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=False, index=True)
    solved_count = Column(Integer, nullable=False, default=0)
    attempted_count = Column(Integer, nullable=False, default=0)
    completed_lessons = Column(Integer, nullable=False, default=0)
    is_completed = Column(Boolean, nullable=False, default=False)
    last_accessed_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    student = relationship("Student", back_populates="topic_progress")
    topic = relationship("Topic", back_populates="topic_progress")


class LessonProgress(Base):
    __tablename__ = "lesson_progress"
    __table_args__ = (UniqueConstraint("student_id", "lesson_id", name="uq_student_lesson"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    lesson_id = Column(Integer, ForeignKey("theory_lessons.id"), nullable=False, index=True)
    is_completed = Column(Boolean, nullable=False, default=False)
    quiz_score = Column(Integer, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    student = relationship("Student", back_populates="lesson_progress")
    lesson = relationship("TheoryLesson", back_populates="progress_records")


class HintHistory(Base):
    __tablename__ = "hint_histories"
    __table_args__ = (UniqueConstraint("student_id", "problem_id", name="uq_student_problem_hint"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    problem_id = Column(Integer, ForeignKey("problems.id"), nullable=False, index=True)
    hints_used = Column(Integer, nullable=False, default=0)
    hint_1 = Column(Text, nullable=True)
    hint_2 = Column(Text, nullable=True)
    hint_3 = Column(Text, nullable=True)
    solution_unlocked = Column(Boolean, nullable=False, default=False)
    solution_data = Column(JSON, nullable=True)
    chat_messages = Column(JSON, nullable=False, default=list)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    student = relationship("Student", back_populates="hint_histories")
    problem = relationship("Problem", back_populates="hint_histories")


class LearningActivity(Base):
    __tablename__ = "learning_activities"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False, index=True)
    activity_date = Column(Date, default=date.today, nullable=False, index=True)
    activity_type = Column(String(40), nullable=False)
    title = Column(String(200), nullable=False)
    topic_id = Column(Integer, nullable=True)
    problem_id = Column(Integer, nullable=True)
    status = Column(String(40), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    student = relationship("Student", back_populates="activities")
